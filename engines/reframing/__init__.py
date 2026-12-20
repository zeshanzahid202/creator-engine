"""Offline active subject tracking & OpenCV + PySceneDetect smart reframing engine."""

from engines.reframing.active_tracker import (
    ASPECT_TARGETS,
    analyze_subject_trajectory,
    convert_active_reframe,
)

__all__ = [
    "ASPECT_TARGETS",
    "analyze_subject_trajectory",
    "convert_active_reframe",
]
