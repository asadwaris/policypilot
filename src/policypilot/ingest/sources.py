"""Source registry loaded from configs/sources.yaml."""

from __future__ import annotations

from pathlib import Path
from typing import Literal

import yaml
from pydantic import BaseModel, Field

from policypilot.ingest.models import Lang, Law

PROJECT_ROOT = Path(__file__).resolve().parents[3]
DEFAULT_CONFIG = PROJECT_ROOT / "configs" / "sources.yaml"
RAW_DIR = PROJECT_ROOT / "data" / "raw"
PROCESSED_DIR = PROJECT_ROOT / "data" / "processed"


class Source(BaseModel):
    id: str
    law: Law
    lang: Lang
    format: Literal["eurlex_html", "pdf"]
    url: str | None = None
    expected: dict[str, int] = Field(default_factory=dict)

    @property
    def extension(self) -> str:
        return "html" if self.format == "eurlex_html" else "pdf"

    def raw_path(self, raw_dir: Path = RAW_DIR) -> Path:
        return raw_dir / f"{self.id}.{self.extension}"


def load_sources(config_path: Path = DEFAULT_CONFIG) -> list[Source]:
    data = yaml.safe_load(config_path.read_text(encoding="utf-8"))
    return [Source(**item) for item in data["sources"]]
