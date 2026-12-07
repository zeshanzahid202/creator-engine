"""
Creator Engine — Campaign Orchestration Interface Boundary (`engines.campaign`)
Architectural contracts for multi-format campaign DAG generation (planned for Day 5+ execution).
"""

from dataclasses import dataclass
from typing import List, Literal, Optional

CampaignExecutionMode = Literal["deterministic", "local_ai", "byok_cloud"]


@dataclass(frozen=True)
class CampaignBriefContract:
    """Clean-room interface defining inputs accepted by future Campaign Factory pipelines."""

    brand_version_id: str
    objective: str
    offer: str
    audience: str
    channels: List[str]
    execution_mode: CampaignExecutionMode = "deterministic"
    source_media_asset_id: Optional[str] = None
