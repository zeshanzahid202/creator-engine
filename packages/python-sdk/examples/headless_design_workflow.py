"""Headless SDK sample: creates a scene from a template and exports PNG without any UI."""

import os
from creator_engine_sdk import CreatorEnginePythonClient


def run_headless(base_url: str, email: str, password: str, out_png: str) -> str:
    client = CreatorEnginePythonClient(base_url=base_url)
    client.login(email, password)
    ws_id = client.list_workspaces()[0]["id"]
    scn = client.create_scene(ws_id, "Headless Aether Launch", template_id="tpl_house_aether_robotics")
    png_bytes = client.export_scene(scn["id"], fmt="png")
    with open(out_png, "wb") as f:
        f.write(png_bytes)
    return out_png


if __name__ == "__main__":
    url = os.getenv("CREATOR_ENGINE_URL", "http://127.0.0.1:8000/api/v1")
    em = os.getenv("CREATOR_ENGINE_EMAIL", "")
    pw = os.getenv("CREATOR_ENGINE_PASSWORD", "")
    if not em or not pw:
        raise SystemExit("Set CREATOR_ENGINE_EMAIL and CREATOR_ENGINE_PASSWORD env vars.")
    print("Exported:", run_headless(url, em, pw, "headless_output.png"))
