"""
UniEraX Creator Engine — BrandDNA v1.0 Schema & Deterministic Enforcement Tests (Week 1 Day 4)
"""

import pytest

from engines.quality.brand_dna import (
    BrandDNAValidationError,
    contrast_ratio,
    find_restricted_terms,
    validate_brand_dna,
)


def _valid_brand_dna():
    return {
        "schemaVersion": "1.0.0",
        "brandVersionId": "bv_test_01",
        "brandName": "Acme Meridian",
        "deterministicRules": {
            "enforcementMode": "deterministic",
            "palette": {
                "primary": "#7650D7",
                "secondary": "#20232E",
                "accent": "#49D5DF",
                "background": "#101116",
                "surface": "#191B24",
                "text_primary": "#F0F0F6",
                "text_inverse": "#101116",
            },
            "typography": {
                "heading": {"family": "system-ui", "weights": [600, 700], "minSizePx": 24, "tracking": -0.01},
                "body": {"family": "system-ui", "weights": [400, 500], "minSizePx": 14, "tracking": 0.0},
                "caption": {"family": "monospace", "weights": [500], "minSizePx": 12, "tracking": 0.02},
            },
            "logoGovernance": {
                "logoAssetId": "asset://logo_acme_01",
                "minWidthPx": 96,
                "clearSpaceRatio": 0.25,
                "allowedCorners": ["top-left", "top-right"],
            },
            "lexicalRules": {
                "maxHeadlineWords": 12,
                "restrictedWords": ["guarantee", "miracle"],
                "requiredDisclaimers": ["Results may vary."],
            },
            "minContrastBody": 4.5,
            "minContrastLarge": 3.0,
            "enforcedSafeZones": ["tiktok_reels", "square_clean"],
        },
        "advisoryGuidance": {
            "enforcementMode": "advisory_non_deterministic",
            "voiceTone": "authoritative",
            "ctaStyle": "direct_action",
            "creativeDirectionNotes": ["Keep composition uncluttered."],
            "allowOptionalAiCopyRewrite": False,
        },
    }


def test_valid_brand_dna_separates_deterministic_and_advisory():
    dna = validate_brand_dna(_valid_brand_dna())
    assert dna.deterministicRules.enforcementMode == "deterministic"
    assert dna.advisoryGuidance.enforcementMode == "advisory_non_deterministic"
    ratio = contrast_ratio(
        dna.deterministicRules.palette.text_primary,
        dna.deterministicRules.palette.background,
    )
    assert ratio >= dna.deterministicRules.minContrastBody


def test_restricted_words_deterministic_stem_matching():
    hits = find_restricted_terms("Our miraculous GUARANTEED growth offer", ["guarantee", "miracle"])
    assert "guarantee" in hits


def test_rejects_invalid_hex_colors_and_logo_bounds():
    bad_hex = _valid_brand_dna()
    bad_hex["deterministicRules"]["palette"]["primary"] = "purple"
    with pytest.raises(BrandDNAValidationError):
        validate_brand_dna(bad_hex)

    bad_logo = _valid_brand_dna()
    bad_logo["deterministicRules"]["logoGovernance"]["minWidthPx"] = 4
    with pytest.raises(BrandDNAValidationError):
        validate_brand_dna(bad_logo)


def test_rejects_wrong_enforcement_mode_or_version():
    bad_ver = _valid_brand_dna()
    bad_ver["schemaVersion"] = "0.9.0"
    with pytest.raises(BrandDNAValidationError):
        validate_brand_dna(bad_ver)

    bad_mode = _valid_brand_dna()
    bad_mode["advisoryGuidance"]["enforcementMode"] = "deterministic"
    with pytest.raises(BrandDNAValidationError):
        validate_brand_dna(bad_mode)
