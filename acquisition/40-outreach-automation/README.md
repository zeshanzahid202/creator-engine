# Creator Engine — Outreach Preparation & Automation System (`acquisition/40-outreach-automation/`)

**Engine:** [`outreach_engine.py`](outreach_engine.py) (`PKR 0`, zero paid CRM/SMTP subscriptions)  
**Safeguards:** Strict `--dry-run` local validation, domain duplicate detection, global opt-out suppression (`suppression_list.csv`), country compliance routing (`CAN-SPAM`, `GDPR/ePrivacy`, `UK PECR`, `Canada CASL`), and hard `Owner_Approval_Status == 'Approved'` enforcement.

---

## Run Dry-Run Pipeline Verification
```powershell
python acquisition/40-outreach-automation/outreach_engine.py --dry-run
```

## Outputs Updated Automatically
- `acquisition/41-sales-dashboard/SALES_METRICS.csv` (100% authentic actual counts — `0` sent / `0` responses until authorized send occurs)
- `acquisition/40-outreach-automation/dry_run_report.json` (domain dedup, suppression enforcement & approval verdict per pilot slot)

**Hard Prohibition:** Never automate LinkedIn connection requests/messages or bypass sending rate limits.
