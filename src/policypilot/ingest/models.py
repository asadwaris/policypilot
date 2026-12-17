"""Data model for parsed legal texts.

A `LegalUnit` is one article, recital or annex in one language. Its `ref`
(e.g. ``gdpr:article:46``) is language-independent, so the same gold label
works for English, German and Arabic questions in the evaluation set.
"""

from __future__ import annotations

from enum import StrEnum

from pydantic import BaseModel, Field, computed_field


class Law(StrEnum):
    GDPR = "gdpr"
    AI_ACT = "ai_act"
    PDPL = "pdpl"


class Lang(StrEnum):
    EN = "en"
    DE = "de"
    AR = "ar"


class UnitType(StrEnum):
    ARTICLE = "article"
    RECITAL = "recital"
    ANNEX = "annex"


LAW_LABELS = {Law.GDPR: "GDPR", Law.AI_ACT: "EU AI Act", Law.PDPL: "Saudi PDPL"}
UNIT_LABELS = {UnitType.ARTICLE: "Art.", UnitType.RECITAL: "Recital", UnitType.ANNEX: "Annex"}


class LegalUnit(BaseModel):
    law: Law
    lang: Lang
    unit_type: UnitType
    number: str = Field(
        description="Article/recital number or annex roman numeral, e.g. '46', 'III'"
    )
    title: str | None = None
    paragraphs: list[str] = Field(default_factory=list)
    source_url: str | None = None

    @computed_field  # type: ignore[prop-decorator]
    @property
    def ref(self) -> str:
        """Language-independent reference, used as the gold label in evaluation."""
        return f"{self.law}:{self.unit_type}:{self.number}"

    @computed_field  # type: ignore[prop-decorator]
    @property
    def uid(self) -> str:
        """Unique id of this unit in this language."""
        return f"{self.ref}:{self.lang}"

    @property
    def text(self) -> str:
        return "\n".join(self.paragraphs)

    @property
    def citation(self) -> str:
        """Human-readable citation, e.g. 'GDPR Art. 46'."""
        return f"{LAW_LABELS[self.law]} {UNIT_LABELS[self.unit_type]} {self.number}"
