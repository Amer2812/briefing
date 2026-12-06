"""Zero-dependency HTTP client built on urllib.request with retries and gzip support."""

from __future__ import annotations

import gzip
import json
import logging
import ssl
import time
import urllib.error
import urllib.request
from typing import Any

LOGGER = logging.getLogger(__name__)

DEFAULT_USER_AGENT = (
    "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36"
)

RETRYABLE_STATUS_CODES = {408, 429, 500, 502, 503, 504}


class HttpRequestError(RuntimeError):
    """Raised when an HTTP request fails after retries."""

    def __init__(self, url: str, status_code: int | None, body: str, message: str = "") -> None:
        self.url = url
        self.status_code = status_code
        self.body = body
        detail = message or f"HTTP {status_code} for {url}"
        super().__init__(detail)


def _decode_response_body(raw_bytes: bytes, content_encoding: str | None) -> str:
    if content_encoding and "gzip" in content_encoding.lower():
        try:
            raw_bytes = gzip.decompress(raw_bytes)
        except OSError:
            pass
    return raw_bytes.decode("utf-8", errors="replace")


def _ssl_context() -> ssl.SSLContext:
    return ssl.create_default_context()


def request_text(
    url: str,
    *,
    method: str = "GET",
    headers: dict[str, str] | None = None,
    data: bytes | None = None,
    timeout: float = 15.0,
    retries: int = 2,
) -> str:
    """Perform an HTTP request and return the decoded response text."""
    req_headers: dict[str, str] = {
        "User-Agent": DEFAULT_USER_AGENT,
        "Accept": "application/json, application/xml, text/xml, text/plain, */*",
        "Accept-Encoding": "gzip",
    }
    if headers:
        req_headers.update(headers)

    last_error: Exception | None = None

    for attempt in range(retries + 1):
        req = urllib.request.Request(url, data=data, headers=req_headers, method=method)
        try:
            with urllib.request.urlopen(req, timeout=timeout, context=_ssl_context()) as resp:
                raw = resp.read()
                encoding = resp.headers.get("Content-Encoding")
                return _decode_response_body(raw, encoding)
        except urllib.error.HTTPError as exc:
            raw_err = exc.read() if exc.fp else b""
            body = _decode_response_body(
                raw_err,
                exc.headers.get("Content-Encoding") if exc.headers else None,
            )
            last_error = HttpRequestError(
                url=url,
                status_code=exc.code,
                body=body[:2000],
                message=f"HTTP {exc.code} for {url}: {body[:300]}",
            )
            if exc.code in RETRYABLE_STATUS_CODES and attempt < retries:
                sleep_s = 1.5 * (2**attempt)
                LOGGER.debug("Retryable HTTP %s for %s; sleeping %.1fs", exc.code, url, sleep_s)
                time.sleep(sleep_s)
                continue
            raise last_error from exc
        except (urllib.error.URLError, TimeoutError, OSError) as exc:
            last_error = HttpRequestError(
                url=url,
                status_code=None,
                body="",
                message=f"Network error for {url}: {exc}",
            )
            if attempt < retries:
                sleep_s = 1.5 * (2**attempt)
                LOGGER.debug("Network error for %s (%s); sleeping %.1fs", url, exc, sleep_s)
                time.sleep(sleep_s)
                continue
            raise last_error from exc

    assert last_error is not None
    raise last_error


def fetch_text(
    url: str,
    *,
    headers: dict[str, str] | None = None,
    timeout: float = 15.0,
    retries: int = 2,
) -> str:
    return request_text(url, method="GET", headers=headers, timeout=timeout, retries=retries)


def fetch_json(
    url: str,
    *,
    headers: dict[str, str] | None = None,
    timeout: float = 15.0,
    retries: int = 2,
) -> Any:
    text = fetch_text(url, headers=headers, timeout=timeout, retries=retries)
    return json.loads(text)


def post_json(
    url: str,
    payload: dict[str, Any],
    *,
    headers: dict[str, str] | None = None,
    timeout: float = 90.0,
    retries: int = 2,
) -> Any:
    body_bytes = json.dumps(payload).encode("utf-8")
    req_headers = {"Content-Type": "application/json"}
    if headers:
        req_headers.update(headers)
    text = request_text(
        url,
        method="POST",
        headers=req_headers,
        data=body_bytes,
        timeout=timeout,
        retries=retries,
    )
    return json.loads(text)
