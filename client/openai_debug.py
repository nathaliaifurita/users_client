"""Retry, token counting, and logging helpers for OpenAI HTTP calls."""

import json
import logging

import requests
import tiktoken
from tenacity import (
    retry,
    retry_if_exception_type,
    stop_after_attempt,
    wait_exponential,
)

LOGGER = logging.getLogger(__name__)
RETRY_STATUS_CODES = {429, 500, 502, 503, 504}
FALLBACK_ENCODING = "cl100k_base"


class RetryableOpenAIError(requests.HTTPError):
    """Raised when an OpenAI response should be retried."""


def count_tokens(text, model):
    """Return the tiktoken count for text, falling back to cl100k_base."""
    if not isinstance(text, str):
        text = json.dumps(text)
    try:
        encoding = tiktoken.encoding_for_model(model)
    except KeyError:
        encoding = tiktoken.get_encoding(FALLBACK_ENCODING)
    return len(encoding.encode(text))


def truncate_to_token_budget(text, model, max_tokens):
    """Return text unchanged or cut to the token budget."""
    try:
        encoding = tiktoken.encoding_for_model(model)
    except KeyError:
        encoding = tiktoken.get_encoding(FALLBACK_ENCODING)
    tokens = encoding.encode(text)
    if len(tokens) <= max_tokens:
        return text
    return encoding.decode(tokens[:max_tokens])


def log_openai_call(kind, model, request_payload, response_payload):
    """Log an OpenAI request, response, and token counts without secrets."""
    request_text = (
        request_payload
        if isinstance(request_payload, str)
        else json.dumps(request_payload)
    )
    response_text = (
        response_payload
        if isinstance(response_payload, str)
        else json.dumps(response_payload)
    )
    LOGGER.info(
        "OpenAI %s model=%s input_tokens=%s output_tokens=%s input=%s output=%s",
        kind,
        model,
        count_tokens(request_text, model),
        count_tokens(response_text, model),
        request_text,
        response_text,
    )


def _should_retry(response):
    """Return True when the status code is retryable."""
    status_code = getattr(response, "status_code", None)
    return isinstance(status_code, int) and (
        status_code in RETRY_STATUS_CODES or status_code >= 500
    )


@retry(
    retry=retry_if_exception_type(RetryableOpenAIError),
    wait=wait_exponential(multiplier=1, min=2, max=60),
    stop=stop_after_attempt(5),
    reraise=True,
)
def post_openai(session, url, payload, timeout=30):
    """POST to OpenAI and retry rate limits and server errors."""
    response = session.post(url, json=payload, timeout=timeout)
    if _should_retry(response):
        raise RetryableOpenAIError(
            f"{response.status_code} retryable OpenAI error",
            response=response,
        )
    response.raise_for_status()
    return response
