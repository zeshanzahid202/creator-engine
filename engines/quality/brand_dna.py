"""
Creator Engine — Machine-Readable Brand DNA v1.0 (`BrandDNA v1.0`)
Clean-room executable brand governance schema explicitly separating deterministic
mechanical rules from subjective/optional AI guidance.
"""

from __future__ import annotations

import math
import re
from typing import Any, Dict, List, Literal, Optional
from pydantic import BaseModel, Field, field_validator, model_validator

from engines.shared_contracts import PLATFORM_SAFE_ZONES

BRAND_DNA_SCHEMA_VERSION = "1.0.0"

_HEX_COLOR_RE = re.compile(r"^#[0-9A-Fa-f]{6}$")
AllowedCorner = Literal["top-left", "top-right", "bottom-left", "bottom-right"]


class BrandDNAValidationError(ValueError):
    """Raised when a BrandDNA v1.0 document violates schema or governance invariants."""


def relative_luminance(hex_color: str) -> float:
    """Compute WCAG 2.1 relative luminance for a 6-digit hex color."""
    cleaned = hex_color.lstrip("#")
    r = int(cleaned[0:2], 16) / 255.0
    g = int(cleaned[2:4], 16) / 255.0
    b = int(cleaned[4:6], 16) / 255.0

    def lin(c: float) -> float:
        return c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4

    return 0.2126 * lin(r) + 0.7152 * lin(g) + 0.0722 * lin(b)


def contrast_ratio(hex_a: str, hex_b: str) -> float:
    """Compute WCAG 2.1 contrast ratio in range [1.0, 21.0]."""
    la = relative_luminance(hex_a)
    lb = relative_luminance(hex_b)
    lighter, darker = max(la, lb), min(la, lb)
    return (lighter + 0.05) / (darker + 0.05)


class BrandPalette(BaseModel):
    primary: str
    secondary: str
    accent: str
    background: str
    surface: str
    text_primary: str
    text_inverse: str

    @model_validator(mode="after")
    def _validate_hex_colors(self) -> "BrandPalette":
        for role in ("primary", "secondary", "accent", "background", "surface", "text_primary", "text_inverse"):
            val = getattr(self, role)
            if not _HEX_COLOR_RE.match(val):
                raise ValueError(f"palette.{role} must be a 6-digit hex string (#RRGGBB)")
        return self


class FontRoleSpec(BaseModel):
    family: str = Field(..., min_length=1, max_length=80)
    weights: List[int] = Field(..., min_length=1)
    minSizePx: int = Field(default=12, ge=8, le=240)
    tracking: float = Field(default=0.0, ge=-0.2, le=1.0)

    @field_validator("weights")
    @classmethod
    def _valid_weights(cls, values: List[int]) -> List[int]:
        for w in values:
            if w < 100 or w > 900 or w % 100 != 0:
                raise ValueError(f"Invalid font weight '{w}'; expected 100..900 step 100")
        return values


class TypographyGovernance(BaseModel):
    heading: FontRoleSpec
    body: FontRoleSpec
    caption: FontRoleSpec


class LogoGovernance(BaseModel):
    logoAssetId: str = Field(..., min_length=2, max_length=128)
    minWidthPx: int = Field(default=96, ge=16, le=2048)
    clearSpaceRatio: float = Field(default=0.25, ge=0.0, le=2.0)
    allowedCorners: List[AllowedCorner] = Field(default_factory=lambda: ["top-left", "top-right"])

    @field_validator("allowedCorners")
    @classmethod
    def _non_empty_corners(cls, corners: List[AllowedCorner]) -> List[AllowedCorner]:
        if not corners:
            raise ValueError("logoGovernance.allowedCorners cannot be empty")
        return corners


class LexicalGovernance(BaseModel):
    maxHeadlineWords: int = Field(default=12, ge=1, le=60)
    restrictedWords: List[str] = Field(default_factory=list)
    requiredDisclaimers: List[str] = Field(default_factory=list)


class DeterministicBrandRules(BaseModel):
    """Rules mechanically evaluated with 100% repeatability without probabilistic AI."""

    enforcementMode: Literal["deterministic"] = "deterministic"
    palette: BrandPalette
    typography: TypographyGovernance
    logoGovernance: LogoGovernance
    lexicalRules: LexicalGovernance
    minContrastBody: float = Field(default=4.5, ge=1.0, le=21.0)
    minContrastLarge: float = Field(default=3.0, ge=1.0, le=21.0)
    enforcedSafeZones: List[str] = Field(default_factory=lambda: ["tiktok_reels", "ig_story", "square_clean"])

    @field_validator("enforcedSafeZones")
    @classmethod
    def _valid_zones(cls, zones: List[str]) -> List[str]:
        for z in zones:
            if z not in PLATFORM_SAFE_ZONES:
                raise ValueError(f"Unknown safe zone preset '{z}'")
        return zones


class SubjectiveAdvisoryGuidance(BaseModel):
    """Subjective style cues and optional AI direction; NOT mechanically guaranteed."""

    enforcementMode: Literal["advisory_non_deterministic"] = "advisory_non_deterministic"
    voiceTone: Literal["authoritative", "energetic", "minimal", "conversational"] = "authoritative"
    ctaStyle: str = Field(default="direct_action", min_length=1)
    creativeDirectionNotes: List[str] = Field(default_factory=list)
    allowOptionalAiCopyRewrite: bool = False


class BrandDNAV1(BaseModel):
    schemaVersion: str
    brandVersionId: str = Field(..., min_length=1, max_length=128)
    brandName: str = Field(..., min_length=1, max_length=128)
    deterministicRules: DeterministicBrandRules
    advisoryGuidance: SubjectiveAdvisoryGuidance

    @field_validator("schemaVersion")
    @classmethod
    def _check_version(cls, value: str) -> str:
        if value != BRAND_DNA_SCHEMA_VERSION:
            raise ValueError(f"Unsupported BrandDNA schemaVersion '{value}'; expected '{BRAND_DNA_SCHEMA_VERSION}'")
        return value


def validate_brand_dna(payload: Dict[str, Any]) -> BrandDNAV1:
    """Validate and return a strict BrandDNA v1.0 object or raise BrandDNAValidationError."""
    try:
        return BrandDNAV1.model_validate(payload)
    except Exception as exc:
        raise BrandDNAValidationError(str(exc)) from exc


def find_restricted_terms(text: str, restricted_words: List[str]) -> List[str]:
    """Deterministic case-insensitive whole-word/stem match for forbidden brand terms."""
    hits: List[str] = []
    lowered = text.lower()
    for term in restricted_words:
        cleaned = term.strip().lower()
        if not cleaned:
            continue
        pattern = re.compile(rf"\b{re.escape(cleaned)}[a-z]*\b")
        if pattern.search(lowered):
            hits.append(term)
    return hits
