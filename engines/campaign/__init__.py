"""
Creator Engine — Campaign Orchestration Interface Boundary (`engines.campaign`)
Integrated multi-channel campaign brief -> SceneGraph + Copy + QualityGate orchestrator.
"""

from dataclasses import dataclass
from typing import List, Literal, Optional

from engines.campaign.factory import CHANNEL_DEFAULTS, build_campaign_deliverables

CampaignExecutionMode = Literal["deterministic", "local_ai", "byok_cloud"]


@dataclass(frozen=True)
class CampaignBriefContract:
    """Clean-room interface defining inputs accepted by Campaign Factory pipelines."""

    brand_version_id: str
    objective: str
    offer: str
    audience: str
    channels: List[str]
    execution_mode: CampaignExecutionMode = "deterministic"
    source_media_asset_id: Optional[str] = None


__all__ = [
    "CampaignBriefContract",
    "CampaignExecutionMode",
    "CHANNEL_DEFAULTS",
    "build_campaign_deliverables",
]
