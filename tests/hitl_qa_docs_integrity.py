# pylint: disable=missing-module-docstring,missing-function-docstring
"""Helpers for HITL QA docs integrity tests."""
from __future__ import annotations

import re
from pathlib import Path

PACK_DIR = "docs/qa-ai-context"
TEST_PATH_RE = re.compile(
    r"(?:\*\*Path:\*\*\s*)?`?(tests/[a-zA-Z0-9_.\/-]+\.py)`?"
    r"|(tests/[a-zA-Z0-9_.\/-]+\.py)"
)
README_LINK_RE = re.compile(r"\]\(\./([^)]+\.(?:md|yaml))\)")
API_ROW_RE = re.compile(r"\|\s*`(GET)`\s*\|\s*`([^`]+)`\s*\|", re.IGNORECASE)
CLIENT_PATH_RE = re.compile(r'session\.get\(f"\{self\.base_url\}(/[^"]+)"')
OPENAPI_PATH_RE = re.compile(r"^\s{2}(/[^\s:]+):", re.MULTILINE)


def project_root() -> Path:
    return Path(__file__).resolve().parents[1]


def read(relative_path: str) -> str:
    full = project_root() / relative_path
    if not full.is_file():
        raise FileNotFoundError(relative_path)
    return full.read_text(encoding="utf-8")


def file_exists(relative_path: str) -> bool:
    return (project_root() / relative_path).is_file()


def extract_test_paths_from_markdown(markdown: str) -> list[str]:
    found: set[str] = set()
    for match in TEST_PATH_RE.finditer(markdown):
        for group in match.groups():
            if group:
                found.add(group)
    return sorted(found)


def extract_markdown_local_links(markdown: str) -> set[str]:
    return set(README_LINK_RE.findall(markdown))


def parse_api_endpoints_markdown(summary: str) -> set[str]:
    return {f"GET {path}" for _, path in API_ROW_RE.findall(summary)}


def parse_client_get_paths(client_source: str) -> set[str]:
    paths = set()
    for match in CLIENT_PATH_RE.finditer(client_source):
        template = match.group(1)
        if "user_id" in template:
            paths.add("GET /users/{id}")
        else:
            paths.add(f"GET {template}")
    return paths


def openapi_excerpt_paths(yaml: str) -> list[str]:
    return list(dict.fromkeys(OPENAPI_PATH_RE.findall(yaml)))


def openapi_response_codes_for_path(excerpt_yaml: str, path: str) -> list[str]:
    section = _slice_openapi_path_section(excerpt_yaml, path)
    return sorted(set(re.findall(r'["\'](\d{3})["\']', section)))


def openapi_full_section_for_path(full_yaml: str, path: str) -> str:
    return _slice_openapi_path_section(full_yaml, path)


def _slice_openapi_path_section(yaml: str, path: str) -> str:
    lines = yaml.splitlines()
    section: list[str] = []
    in_path = False
    for line in lines:
        if re.match(rf"^\s{{2}}{re.escape(path)}:", line):
            in_path = True
            section = [line]
            continue
        if in_path and re.match(r"^\s{2}/", line):
            break
        if in_path and re.match(r"^[a-zA-Z]", line):
            break
        if in_path:
            section.append(line)
    return "\n".join(section)


def set_diff_message(left: set[str], right: set[str], left_label: str, right_label: str) -> str:
    only_left = sorted(left - right)
    only_right = sorted(right - left)
    return f"{left_label} only: {only_left}\n{right_label} only: {only_right}"
