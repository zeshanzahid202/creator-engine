#!/usr/bin/env python3
"""
Creator Engine — Deterministic Day 11 Buyer Qualification Scorer & CRM Sync
Scores all 124 buyers in MASTER_BUYER_DATABASE.csv using the Day 11 rubric:
  Strategic_Alignment (25) + Genuine_Intent (20, strictly 0 pre-outreach)
  + Decision_Authority (15) + Acquisition_Capacity (15)
  + Technical_Integration (15) + Confidentiality_Readiness (10, strictly 0 pre-outreach).

Zero synthetic intent, replies, or NDA readiness is permitted.
"""

from __future__ import annotations

import csv
from pathlib import Path
from typing import Dict, List


ROOT = Path(__file__).resolve().parents[2]
MASTER_DB = ROOT / "acquisition" / "34-buyer-database" / "MASTER_BUYER_DATABASE.csv"
PILOT_QUEUE = ROOT / "acquisition" / "45-outreach-approvals" / "PILOT_APPROVAL_QUEUE.csv"
QUALIFIED_CSV = Path(__file__).resolve().parent / "QUALIFIED_BUYERS.csv"
CRM_CSV = ROOT / "acquisition" / "30-buyer-crm" / "BUYER_PIPELINE.csv"


def _score_authority(role: str, channel: str, info: str, unverified: str) -> int:
    role_l = role.lower()
    chan_l = channel.lower()
    unv_l = unverified.lower()
    base = 10
    if any(k in role_l for k in ("ceo", "founder", "cto", "cpo", "corp dev", "m&a", "president")):
        base += 2
    if "@" in chan_l:
        base += 2
    elif "contact" in chan_l or "ir" in chan_l:
        base += 1
    if any(k in unv_l for k in ("pe", "vista", "stg", "holdco", "massive", "parent")):
        base -= 2
    if "no direct" in unv_l or "unverified" in unv_l:
        base -= 1
    return max(7, min(15, base))


def _score_tech_compatibility(integration_20: int, tech_15: int) -> int:
    scaled = round((integration_20 + tech_15) * 15 / 35)
    return max(6, min(15, scaled))


def main() -> None:
    if not MASTER_DB.exists():
        raise FileNotFoundError(f"Missing master buyer database: {MASTER_DB}")

    pilot_companies = set()
    if PILOT_QUEUE.exists():
        with PILOT_QUEUE.open("r", encoding="utf-8", newline="") as f:
            for row in csv.DictReader(f):
                pilot_companies.add(row["Company_Name"].strip())

    qualified_rows: List[Dict[str, str]] = []
    crm_rows: List[Dict[str, str]] = []

    with MASTER_DB.open("r", encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        for idx, row in enumerate(reader, start=1):
            company = row["Company_Name"].strip()
            avoid = row["Avoid_PreRevenue"].strip().upper() == "YES"
            strategic_25 = int(row["Strategic_Alignment_25"])
            intent_20 = 0  # Strict rule: 0 outreach sent -> 0 verified intent
            authority_15 = _score_authority(
                row["Decision_Maker_Role"],
                row["Public_Business_Contact_Channel"],
                row["Public_Company_Info"],
                row["Unverified_Criteria_Notes"],
            )
            capacity_15 = int(row["Est_Capacity_15"])
            tech_15 = _score_tech_compatibility(
                int(row["Integration_Potential_20"]),
                int(row["Tech_Alignment_15"]),
            )
            conf_readiness_10 = 0  # Strict rule: 0 NDAs or POFs initiated

            desk_max_70 = strategic_25 + authority_15 + capacity_15 + tech_15
            total_day11_100 = desk_max_70 + intent_20 + conf_readiness_10

            if avoid:
                qual_tier = "Disqualified (Pre-Revenue / Scale Mismatch)"
                crm_stage = "Rejected"
                approval_state = "Suppressed (Do Not Contact)"
            elif desk_max_70 >= 58:
                qual_tier = "Tier 1 - Priority Qualified (Desk Fit >=58/70)"
                crm_stage = "Qualified"
                approval_state = (
                    "Wave-1 Pilot Queued (Pending Owner Approval + CB-01..05)"
                    if company in pilot_companies
                    else "Ready for Owner Review"
                )
            elif desk_max_70 >= 50:
                qual_tier = "Tier 2 - Qualified Candidate (Desk Fit 50-57/70)"
                crm_stage = "Qualified"
                approval_state = (
                    "Wave-1 Pilot Queued (Pending Owner Approval + CB-01..05)"
                    if company in pilot_companies
                    else "Wave-2 Qualified Pool"
                )
            else:
                qual_tier = "Tier 3 - Secondary Research Pool (<50/70)"
                crm_stage = "Researched"
                approval_state = "Secondary Hold"

            qualified_rows.append(
                {
                    "Day11_Rank": str(idx),
                    "Company_Name": company,
                    "Country": row["Country"],
                    "Strategic_Category": row["Strategic_Category"],
                    "CRM_Stage": crm_stage,
                    "Qualification_Tier": qual_tier,
                    "Strategic_Alignment_25": str(strategic_25),
                    "Genuine_Intent_20": str(intent_20),
                    "Decision_Authority_15": str(authority_15),
                    "Acquisition_Capacity_15": str(capacity_15),
                    "Tech_Integration_15": str(tech_15),
                    "Confidentiality_Readiness_10": str(conf_readiness_10),
                    "Day11_Desk_Score_70": str(desk_max_70),
                    "Day11_Total_Score_100": str(total_day11_100),
                    "Day10_Research_Fit_100": row["Total_Score_100"],
                    "Decision_Maker_Role": row["Decision_Maker_Role"],
                    "Public_Contact_Channel": row["Public_Business_Contact_Channel"],
                    "Jurisdiction_Compliance": row["Jurisdiction_Compliance"],
                    "Outreach_Approval_State": approval_state,
                    "Intent_Verification_Status": "Unverified (0 Messages Sent)",
                }
            )

            crm_rows.append(
                {
                    "Company": company,
                    "Website": row["Official_Website"],
                    "Country": row["Country"],
                    "Buyer_Category": row["Strategic_Category"],
                    "Buyer_Fit_Score": row["Total_Score_100"],
                    "Day11_Qualification_Score": f"{total_day11_100}/100 (Desk {desk_max_70}/70)",
                    "Public_Business_Contact": row["Public_Business_Contact_Channel"],
                    "Decision_Maker_Role": row["Decision_Maker_Role"],
                    "Research_Source": row["Research_Source"],
                    "Acquisition_Hypothesis": row["CE_Integration_Opportunity"],
                    "Outreach_Channel": "None (Suppressed)" if avoid else "Email / Manual LinkedIn (Pending Approval)",
                    "Outreach_Status": crm_stage,
                    "Last_Contact_Date": "None",
                    "Next_Follow_Up_Date": "Suppressed" if avoid else "Pending CB-01..05 & Owner Approval",
                    "Reply_Status": "Not Contacted",
                    "Buyer_Qualification": qual_tier,
                    "Demo_Status": "Not Scheduled",
                    "Confidentiality_Status": "Stage 1 Teaser Ready (No NDA Yet)",
                    "Negotiation_Stage": "Not Initiated",
                    "Notes": approval_state,
                }
            )

    # Sort qualified rows descending by Day11_Desk_Score_70, then Day10_Research_Fit_100
    qualified_rows.sort(
        key=lambda r: (
            r["CRM_Stage"] == "Rejected",
            -int(r["Day11_Desk_Score_70"]),
            -int(r["Day10_Research_Fit_100"]),
        )
    )
    for rank, r in enumerate(qualified_rows, start=1):
        r["Day11_Rank"] = str(rank)

    q_fields = list(qualified_rows[0].keys())
    with QUALIFIED_CSV.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=q_fields)
        writer.writeheader()
        writer.writerows(qualified_rows)

    c_fields = list(crm_rows[0].keys())
    with CRM_CSV.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=c_fields)
        writer.writeheader()
        writer.writerows(crm_rows)

    counts = {
        "total": len(qualified_rows),
        "qualified": sum(1 for r in qualified_rows if r["CRM_Stage"] == "Qualified"),
        "tier1": sum(1 for r in qualified_rows if r["Qualification_Tier"].startswith("Tier 1")),
        "tier2": sum(1 for r in qualified_rows if r["Qualification_Tier"].startswith("Tier 2")),
        "researched": sum(1 for r in qualified_rows if r["CRM_Stage"] == "Researched"),
        "rejected": sum(1 for r in qualified_rows if r["CRM_Stage"] == "Rejected"),
        "max_score": max(int(r["Day11_Total_Score_100"]) for r in qualified_rows),
    }
    print("Day 11 Qualification & CRM Sync Summary:", counts)


if __name__ == "__main__":
    main()
