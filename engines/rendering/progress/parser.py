"""
UniEraX Creator Engine — FFmpeg Progress Stream Parser
Parses realtime key-value progress events into percentage, elapsed time, and speed.
"""

from typing import Dict, Any, Optional

class ProgressTracker:
    def __init__(self, total_duration_seconds: float):
        self.total_duration_us = total_duration_seconds * 1_000_000 if total_duration_seconds > 0 else 0
        self.current_percent = 0
        self.current_stage = "Processing"
        self.speed = "1.0x"
        self.fps = 0.0

    def update_from_chunk(self, data: Dict[str, str]) -> Optional[Dict[str, Any]]:
        """
        Process a single key=value mapping from FFmpeg -progress output.
        Returns a progress summary dict when a percentage update occurs.
        """
        if "out_time_us" in data:
            try:
                out_us = int(data["out_time_us"])
                if self.total_duration_us > 0:
                    pct = int(min(99, max(1, (out_us / self.total_duration_us) * 100)))
                    self.current_percent = pct
            except ValueError:
                pass

        if "speed" in data:
            self.speed = data["speed"]

        if "fps" in data:
            try:
                self.fps = float(data["fps"])
            except ValueError:
                pass

        if data.get("progress") == "end":
            self.current_percent = 100
            self.current_stage = "Completed"
            return {
                "progress_percentage": 100,
                "current_stage": "Completed",
                "speed": self.speed,
                "fps": self.fps
            }

        return {
            "progress_percentage": self.current_percent,
            "current_stage": self.current_stage,
            "speed": self.speed,
            "fps": self.fps
        }
