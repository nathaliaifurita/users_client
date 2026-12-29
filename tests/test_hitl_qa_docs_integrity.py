# pylint: disable=missing-module-docstring
from pathlib import Path

import hitl_qa_docs_integrity as integrity

PACK_DIR = integrity.PACK_DIR

REQUIRED_ROOT_FILES = [
    ".cursor/rules/qa-ai-testing.mdc",
    "copilot-instructions.md",
    ".github/pull_request_template.md",
]

REQUIRED_PACK_FILES = [
    "repo-tree.md",
    "exemplar-test.md",
    "api-endpoints.md",
    "naming-conventions.md",
    "how-we-mock.md",
    "openapi-excerpt.yaml",
    "phase0-repo-baseline.md",
    "phase1-verification.md",
    "phase2-trial-record.md",
    "phase3-daily-workflow.md",
    "phase4-mutation-audit.md",
    "phase4-audit-record.md",
    "phase5-ci-triage.md",
    "phase5-triage-record.md",
    "docs-integrity-audit.md",
]

PHASE4_AUDITED_TESTS = [
    ("tests/test_users_client.py", "test_get_all_users_raises_when_request_fails"),
    ("tests/test_users_client.py", "test_get_user_invalid_ids"),
    ("tests/test_users_client.py", "test_user_requests_normalize_base_url_and_use_timeout"),
]

REPO_TREE_ANCHORS = [
    "client/users_client.py",
    "tests/conftest.py",
    "tests/test_users_client.py",
]


class TestHitlQaDocsIntegrity:
    def test_a_inventory_required_files_exist(self):
        paths = REQUIRED_ROOT_FILES + [f"{PACK_DIR}/{name}" for name in REQUIRED_PACK_FILES]
        for path in paths:
            assert integrity.file_exists(path), f"missing {path}"

    def test_a_copilot_points_at_existing_paths(self):
        body = integrity.read("copilot-instructions.md")
        assert ".cursor/rules/qa-ai-testing.mdc" in body
        assert "docs/qa-ai-context/" in body
        assert integrity.file_exists("docs/qa-ai-context/phase3-daily-workflow.md")

    def test_a_readme_indexes_pack_files(self):
        readme = integrity.read(f"{PACK_DIR}/README.md")
        linked = integrity.extract_markdown_local_links(readme)
        for file in REQUIRED_PACK_FILES:
            assert file in linked, f"README must link ./{file}"
        pack_dir = integrity.project_root() / PACK_DIR
        for entry in sorted(pack_dir.iterdir()):
            if entry.name == "README.md" or entry.suffix not in {".md", ".yaml"}:
                continue
            assert entry.name in linked, f"orphan pack file: {entry.name}"

    def test_a_pr_template_hitl_lines(self):
        body = integrity.read(".github/pull_request_template.md")
        assert "AI-assisted" in body
        assert "Phase 4" in body

    def test_b_exemplar_test_paths_exist(self):
        markdown = integrity.read(f"{PACK_DIR}/exemplar-test.md")
        for path in integrity.extract_test_paths_from_markdown(markdown):
            assert integrity.file_exists(path), f"exemplar path missing: {path}"

    def test_b_how_we_mock_matches_conftest(self):
        doc = integrity.read(f"{PACK_DIR}/how-we-mock.md")
        conftest = integrity.read("tests/conftest.py")
        assert "patch.object" in doc
        assert "patch.object" in conftest

    def test_c_api_endpoints_match_client(self):
        client_src = integrity.read("client/users_client.py")
        summary = integrity.read(f"{PACK_DIR}/api-endpoints.md")
        from_client = integrity.parse_client_get_paths(client_src)
        from_summary = integrity.parse_api_endpoints_markdown(summary)
        assert from_client == from_summary, integrity.set_diff_message(
            from_client, from_summary, "client", "api-endpoints.md"
        )

    def test_c_openapi_excerpt_paths_in_api_endpoints(self):
        excerpt = integrity.read(f"{PACK_DIR}/openapi-excerpt.yaml")
        endpoints = integrity.read(f"{PACK_DIR}/api-endpoints.md")
        for path in integrity.openapi_excerpt_paths(excerpt):
            assert path in endpoints, f"api-endpoints missing path {path}"
            for code in integrity.openapi_response_codes_for_path(excerpt, path):
                assert code in endpoints

    def test_c_repo_tree_anchors_exist(self):
        for rel in REPO_TREE_ANCHORS:
            assert integrity.file_exists(rel), f"repo-tree anchor missing: {rel}"

    def test_c5_phase5_documents_ci_workflow(self):
        body = integrity.read(f"{PACK_DIR}/phase5-ci-triage.md")
        assert "ci.yml" in body
        assert "pytest" in body

    def test_c5_phase4_audit_themes_exist_as_tests(self):
        audit = integrity.read(f"{PACK_DIR}/phase4-audit-record.md")
        for file, test_name in PHASE4_AUDITED_TESTS:
            assert file.replace("_", "_") in audit or test_name in audit
            source = integrity.read(file)
            assert f"def {test_name}" in source

    def test_c5_ci_workflow_runs_pytest_on_main(self):
        workflow = integrity.read(".github/workflows/ci.yml")
        assert "pull_request" in workflow
        assert "main" in workflow
        assert "pytest" in workflow