"""
Creator Engine — Shared Contracts Python Boundary
Clean-room contract constants, safe zone presets, and aspect ratio definitions shared across engines.
"""

from typing import Dict, Tuple, Literal, TypedDict

AspectRatioPreset = Literal["1:1", "4:5", "3:4", "9:16", "16:9", "1.91:1", "1.75:1", "21:9", "custom"]
SafeZonePreset = Literal[
    "square_clean",
    "portrait_feed",
    "ig_story",
    "tiktok_reels",
    "yt_shorts",
    "yt_thumbnail",
    "youtube_banner",
    "landscape_web",
    "presentation_slide",
    "print_poster",
    "business_card",
    "instagram_square",
    "instagram_4_5",
    "tiktok_9_16",
    "youtube_16_9",
]
AdaptiveLayoutFormat = Literal[
    "square_post",
    "portrait_post",
    "story",
    "reel",
    "youtube_thumbnail",
    "youtube_banner",
    "landscape_ad",
    "presentation_slide",
    "print_poster",
    "business_card",
    "website_banner",
    "custom",
]

PLATFORM_SAFE_ZONES: Dict[str, Dict[str, int]] = {
    "square_clean": {"top": 64, "right": 64, "bottom": 64, "left": 64},
    "portrait_feed": {"top": 72, "right": 64, "bottom": 96, "left": 64},
    "ig_story": {"top": 220, "right": 64, "bottom": 280, "left": 64},
    "tiktok_reels": {"top": 150, "right": 140, "bottom": 420, "left": 64},
    "yt_shorts": {"top": 140, "right": 140, "bottom": 380, "left": 64},
    "yt_thumbnail": {"top": 48, "right": 64, "bottom": 104, "left": 64},
    "youtube_banner": {"top": 180, "right": 320, "bottom": 180, "left": 320},
    "landscape_web": {"top": 56, "right": 80, "bottom": 56, "left": 80},
    "presentation_slide": {"top": 72, "right": 96, "bottom": 80, "left": 96},
    "print_poster": {"top": 84, "right": 84, "bottom": 96, "left": 84},
    "business_card": {"top": 44, "right": 56, "bottom": 44, "left": 56},
    "instagram_square": {"top": 64, "right": 64, "bottom": 64, "left": 64},
    "instagram_4_5": {"top": 72, "right": 64, "bottom": 96, "left": 64},
    "tiktok_9_16": {"top": 150, "right": 140, "bottom": 420, "left": 64},
    "youtube_16_9": {"top": 56, "right": 80, "bottom": 56, "left": 80},
}

PRESET_DIMENSIONS: Dict[str, Tuple[int, int]] = {
    "1:1": (1080, 1080),
    "4:5": (1080, 1350),
    "3:4": (1080, 1440),
    "9:16": (1080, 1920),
    "16:9": (1920, 1080),
    "1.91:1": (1200, 628),
    "1.75:1": (1050, 600),
    "21:9": (1920, 822),
}


class AdaptiveLayoutProfileSpec(TypedDict):
    id: str
    label: str
    aspectRatio: str
    width: int
    height: int
    safeZonePreset: str
    category: str
    minHeadlinePx: int
    minBodyPx: int
    ctaReservedBottom: int


ADAPTIVE_FORMAT_PROFILES: Dict[str, AdaptiveLayoutProfileSpec] = {
    "square_post": {
        "id": "square_post",
        "label": "Square Post",
        "aspectRatio": "1:1",
        "width": 1080,
        "height": 1080,
        "safeZonePreset": "square_clean",
        "category": "social_feed",
        "minHeadlinePx": 44,
        "minBodyPx": 22,
        "ctaReservedBottom": 0,
    },
    "portrait_post": {
        "id": "portrait_post",
        "label": "Portrait Post",
        "aspectRatio": "4:5",
        "width": 1080,
        "height": 1350,
        "safeZonePreset": "portrait_feed",
        "category": "social_feed",
        "minHeadlinePx": 46,
        "minBodyPx": 24,
        "ctaReservedBottom": 0,
    },
    "story": {
        "id": "story",
        "label": "Story",
        "aspectRatio": "9:16",
        "width": 1080,
        "height": 1920,
        "safeZonePreset": "ig_story",
        "category": "vertical_story",
        "minHeadlinePx": 52,
        "minBodyPx": 26,
        "ctaReservedBottom": 180,
    },
    "reel": {
        "id": "reel",
        "label": "Reel / Short",
        "aspectRatio": "9:16",
        "width": 1080,
        "height": 1920,
        "safeZonePreset": "tiktok_reels",
        "category": "vertical_video",
        "minHeadlinePx": 52,
        "minBodyPx": 26,
        "ctaReservedBottom": 260,
    },
    "youtube_thumbnail": {
        "id": "youtube_thumbnail",
        "label": "YouTube Thumbnail",
        "aspectRatio": "16:9",
        "width": 1280,
        "height": 720,
        "safeZonePreset": "yt_thumbnail",
        "category": "video_cover",
        "minHeadlinePx": 56,
        "minBodyPx": 24,
        "ctaReservedBottom": 40,
    },
    "landscape_ad": {
        "id": "landscape_ad",
        "label": "Landscape Ad",
        "aspectRatio": "1.91:1",
        "width": 1200,
        "height": 628,
        "safeZonePreset": "landscape_web",
        "category": "display_ad",
        "minHeadlinePx": 38,
        "minBodyPx": 18,
        "ctaReservedBottom": 0,
    },
    "presentation_slide": {
        "id": "presentation_slide",
        "label": "Presentation Slide",
        "aspectRatio": "16:9",
        "width": 1920,
        "height": 1080,
        "safeZonePreset": "presentation_slide",
        "category": "presentation",
        "minHeadlinePx": 54,
        "minBodyPx": 26,
        "ctaReservedBottom": 0,
    },
    "custom": {
        "id": "custom",
        "label": "Custom Dimensions",
        "aspectRatio": "custom",
        "width": 1080,
        "height": 1080,
        "safeZonePreset": "square_clean",
        "category": "custom",
        "minHeadlinePx": 32,
        "minBodyPx": 16,
        "ctaReservedBottom": 0,
    },
}
