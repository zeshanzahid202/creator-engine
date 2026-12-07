"""
Creator Engine — Shared Contracts Python Boundary
Clean-room contract constants, safe zone presets, and aspect ratio definitions shared across engines.
"""

from typing import Dict, Tuple, Literal

AspectRatioPreset = Literal["1:1", "4:5", "9:16", "16:9", "1.91:1"]
SafeZonePreset = Literal["square_clean", "ig_story", "tiktok_reels", "yt_shorts", "landscape_web"]

PLATFORM_SAFE_ZONES: Dict[str, Dict[str, int]] = {
    "square_clean": {"top": 64, "right": 64, "bottom": 64, "left": 64},
    "ig_story": {"top": 220, "right": 64, "bottom": 280, "left": 64},
    "tiktok_reels": {"top": 150, "right": 140, "bottom": 420, "left": 64},
    "yt_shorts": {"top": 140, "right": 140, "bottom": 380, "left": 64},
    "landscape_web": {"top": 56, "right": 80, "bottom": 56, "left": 80},
}

PRESET_DIMENSIONS: Dict[str, Tuple[int, int]] = {
    "1:1": (1080, 1080),
    "4:5": (1080, 1350),
    "9:16": (1080, 1920),
    "16:9": (1920, 1080),
    "1.91:1": (1200, 628),
}
