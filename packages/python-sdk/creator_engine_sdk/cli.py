"""Machine-readable CLI for UniEraX Creator Engine (`creator-engine`)."""

from __future__ import annotations

import argparse
import getpass
import json
import os
import sys
from typing import Any, List, Optional

from creator_engine_sdk.client import CreatorEngineError, CreatorEnginePythonClient, verify_webhook_signature


def _emit(payload: Any, as_json: bool) -> None:
    if as_json:
        print(json.dumps(payload, indent=2, default=str))
    else:
        print(payload if isinstance(payload, str) else json.dumps(payload, indent=2, default=str))


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="creator-engine", description="UniEraX Creator Engine Developer CLI")
    p.add_argument("--base-url", default=os.getenv("CREATOR_ENGINE_URL", "http://127.0.0.1:8000/api/v1"))
    p.add_argument("--token-env", default="CREATOR_ENGINE_TOKEN", help="Env var holding bearer token (never pass secrets in argv)")
    p.add_argument("--json", action="store_true", help="Output machine-readable JSON")

    sub = p.add_subparsers(dest="command", required=True)

    sub.add_parser("health", help="Check API health")

    login_p = sub.add_parser("login", help="Authenticate interactively and print token")
    login_p.add_argument("--email", required=True)

    sub.add_parser("workspaces", help="List workspaces")
    sub.add_parser("templates", help="List SceneGraph templates")
    sub.add_parser("coverage", help="Show OpenAPI operation coverage")

    sc_p = sub.add_parser("scene-create", help="Create scene from template")
    sc_p.add_argument("--workspace-id", required=True)
    sc_p.add_argument("--title", required=True)
    sc_p.add_argument("--template-id", default="tpl_product_launch")

    wf_p = sub.add_parser("workflow-run", help="Run 7-step production DAG")
    wf_p.add_argument("--workspace-id", required=True)
    wf_p.add_argument("--name", required=True)
    wf_p.add_argument("--offer", required=True)

    jobs_p = sub.add_parser("jobs", help="List workspace jobs")
    jobs_p.add_argument("--workspace-id", required=True)

    wh_p = sub.add_parser("webhook-verify", help="Verify HMAC webhook signature")
    wh_p.add_argument("--secret-env", default="CREATOR_ENGINE_WEBHOOK_SECRET")
    wh_p.add_argument("--timestamp", required=True)
    wh_p.add_argument("--body", required=True)
    wh_p.add_argument("--signature", required=True)

    return p


def main(argv: Optional[List[str]] = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    token = os.getenv(args.token_env)
    client = CreatorEnginePythonClient(base_url=args.base_url, token=token)

    try:
        if args.command == "health":
            _emit(client.health(), args.json)
        elif args.command == "login":
            pw = getpass.getpass("Password: ")
            _emit(client.login(args.email, pw), args.json)
        elif args.command == "workspaces":
            _emit(client.list_workspaces(), args.json)
        elif args.command == "templates":
            _emit(client.list_templates(), args.json)
        elif args.command == "coverage":
            _emit(client.openapi_coverage(), args.json)
        elif args.command == "scene-create":
            _emit(client.create_scene(args.workspace_id, args.title, args.template_id), args.json)
        elif args.command == "workflow-run":
            _emit(client.execute_workflow({"workspace_id": args.workspace_id, "campaign_name": args.name, "offer": args.offer}), args.json)
        elif args.command == "jobs":
            _emit(client.list_jobs(args.workspace_id), args.json)
        elif args.command == "webhook-verify":
            sec = os.getenv(args.secret_env, "")
            ok = verify_webhook_signature(sec, args.timestamp, args.body.encode("utf-8"), args.signature)
            _emit({"valid": ok}, args.json)
            return 0 if ok else 2
        return 0
    except CreatorEngineError as exc:
        _emit({"error": str(exc), "status_code": exc.status_code}, args.json)
        return 1


if __name__ == "__main__":
    sys.exit(main())
