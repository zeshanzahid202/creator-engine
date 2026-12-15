# Deployment & Clean-Installation Verification

Canonical setup & handover manuals:
- [`INSTALLATION.md`](../../INSTALLATION.md)
- [`DEPLOYMENT.md`](../../DEPLOYMENT.md)
- [`TROUBLESHOOTING.md`](../../TROUBLESHOOTING.md)
- [`docs/BUYER_HANDOVER_GUIDE.md`](../../docs/BUYER_HANDOVER_GUIDE.md)
- [`scripts/start-local.ps1`](../../scripts/start-local.ps1) / [`scripts/start-local.sh`](../../scripts/start-local.sh)

## Fresh Clean-Install Test Evidence (`task-1905`)
Extracted the clean-room `v1.0.0-RC.1` archive (`723,369 bytes`, `305` files prior to adding Day 7 docs; subsequently rebuilt with all docs to `335` clean-room files) into `%TEMP%\ce_clean_install_rc1` completely isolated from the repository:
1. `npm ci --prefer-offline` -> `216` audited packages, `0` vulnerabilities.
2. `npm run typecheck:studio` -> all 5 clean-room TypeScript workspaces passed (`RC=0`).
3. `npm run build:studio` -> built `apps/studio/dist` in `4.78s` (`RC=0`).
4. `python scripts/create_acquisition_demo.py --out-dir demo_sandbox` -> ran Alembic `0001..0003` (`39` tables), generated SVG (`1,784 B`), PNG (`54,448 B`), PDF (`79,358 B`), Workflow DAG (`completed`), Batch (`3/3`), Audio (`1.5s` / `64` bins), Video WebM (`13,365 B`) -> `CLEAN_INSTALL_VERIFIED=TRUE`.
