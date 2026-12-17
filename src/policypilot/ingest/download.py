"""Download official law texts with retries and content validation.

EUR-Lex sometimes answers scripts with a bot-protection page instead of the
law. We detect that (no "Article"/"Artikel" headings) and ask the user to save
the page manually from a browser instead of silently storing garbage.
"""

from __future__ import annotations

from pathlib import Path

import httpx
from tenacity import retry, retry_if_exception_type, stop_after_attempt, wait_exponential

from policypilot.ingest.sources import RAW_DIR, Source

USER_AGENT = "PolicyPilot/0.1 (portfolio research project; +https://github.com/)"


class ManualDownloadRequired(RuntimeError):
    """Raised when a source cannot be fetched automatically."""


class RetryableHTTPError(RuntimeError):
    pass


@retry(
    retry=retry_if_exception_type((httpx.TransportError, RetryableHTTPError)),
    stop=stop_after_attempt(3),
    wait=wait_exponential(multiplier=2, max=20),
    reraise=True,
)
def _fetch(client: httpx.Client, url: str) -> httpx.Response:
    response = client.get(url)
    if response.status_code == 429 or response.status_code >= 500:
        raise RetryableHTTPError(f"HTTP {response.status_code} for {url}")
    return response


def looks_valid(source: Source, content: bytes) -> bool:
    if source.format == "pdf":
        return content.startswith(b"%PDF")
    text = content.decode("utf-8", errors="ignore")
    return ("Article" in text or "Artikel" in text) and len(text) > 50_000


def manual_instructions(source: Source, raw_dir: Path) -> str:
    where = source.url or "the official website (see configs/sources.yaml)"
    return (
        f"Could not download '{source.id}' automatically.\n"
        f"  1. Open {where} in your browser\n"
        f"  2. Save the page/file as: {source.raw_path(raw_dir)}\n"
        f"     (HTML: File > Save Page As > 'Web Page, HTML only')"
    )


def download_source(source: Source, raw_dir: Path = RAW_DIR, force: bool = False) -> Path:
    target = source.raw_path(raw_dir)
    if target.exists() and not force:
        return target
    if not source.url:
        raise ManualDownloadRequired(manual_instructions(source, raw_dir))

    target.parent.mkdir(parents=True, exist_ok=True)
    with httpx.Client(
        headers={"User-Agent": USER_AGENT}, follow_redirects=True, timeout=60
    ) as client:
        try:
            response = _fetch(client, source.url)
        except (httpx.TransportError, RetryableHTTPError) as exc:
            raise ManualDownloadRequired(manual_instructions(source, raw_dir)) from exc

    if response.status_code != 200 or not looks_valid(source, response.content):
        raise ManualDownloadRequired(manual_instructions(source, raw_dir))
    target.write_bytes(response.content)
    return target
