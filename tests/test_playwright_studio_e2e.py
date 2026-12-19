"""Headless Browser E2E Verification via Playwright (`channel='chrome'/'msedge'`, PKR 0 offline safe)."""

import os
import subprocess
import time
import urllib.request
from pathlib import Path

import pytest


def _find_browser_channel() -> str | None:
    if Path(r"C:\Program Files\Google\Chrome\Application\chrome.exe").is_file():
        return "chrome"
    if Path(r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe").is_file():
        return "msedge"
    return None


def test_playwright_studio_dist_headless_smoke(tmp_path):
    channel = _find_browser_channel()
    if channel is None:
        pytest.skip("No local Chrome/Edge/Playwright browser channel available")

    from playwright.sync_api import sync_playwright

    repo_root = Path(__file__).resolve().parents[1]
    dist_dir = repo_root / "apps" / "studio" / "dist"
    if not (dist_dir / "index.html").is_file():
        pytest.skip("apps/studio/dist not built yet")

    # Serve built static bundle directly via Python http.server (0 external network calls)
    port = 3199
    proc = subprocess.Popen(
        ["python", "-m", "http.server", str(port), "--bind", "127.0.0.1", "--directory", str(dist_dir)],
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
    )
    try:
        ready = False
        for _ in range(20):
            try:
                with urllib.request.urlopen(f"http://127.0.0.1:{port}/", timeout=1) as resp:
                    if resp.status == 200:
                        ready = True
                        break
            except Exception:
                time.sleep(0.25)
        assert ready, "Static Studio bundle server failed to boot"

        console_errors: list[str] = []
        page_errors: list[str] = []
        failed_requests: list[tuple[str, str]] = []
        with sync_playwright() as p:
            browser = p.chromium.launch(channel=channel, headless=True)
            page = browser.new_page(viewport={"width": 1440, "height": 900})
            page.on("console", lambda m: console_errors.append(m.text) if m.type == "error" else None)
            page.on("pageerror", lambda e: page_errors.append(str(e)))
            page.on("requestfailed", lambda r: failed_requests.append((r.url, str(r.failure or ""))))
            # Bind & close an unused ephemeral port so static bundle smoke never collides with a host API on :8000
            import socket
            with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
                s.bind(("127.0.0.1", 0))
                closed_api_port = s.getsockname()[1]
            page.goto(f"http://127.0.0.1:{port}/?apiBase=http://127.0.0.1:{closed_api_port}/api/v1", wait_until="networkidle")
            heading = page.locator("h1").first.inner_text()
            assert "Creator Engine" in heading
            page.get_by_role("button", name="Light Mode").click()
            assert page.evaluate("document.documentElement.getAttribute('data-theme')") == "light"
            page.get_by_role("button", name="Dark Mode").click()
            assert page.evaluate("document.documentElement.getAttribute('data-theme')") == "dark"
            page.wait_for_timeout(300)
            browser.close()

        assert not page_errors, f"Uncaught JS errors: {page_errors}"
        non_closed_api_failures = [
            (url, err) for (url, err) in failed_requests
            if not url.startswith(f"http://127.0.0.1:{closed_api_port}/")
        ]
        assert not non_closed_api_failures, f"Unexpected failed network requests: {non_closed_api_failures}"
        # Only tolerate browser console resource errors caused directly by the intentional closed offline apiBase port
        unexpected_console = [
            e for e in console_errors
            if "127.0.0.1:8000" not in e
            and "Failed to fetch" not in e
            and "ERR_CONNECTION_REFUSED" not in e
            and not (failed_requests and not non_closed_api_failures and "Failed to load resource: net::ERR_FAILED" in e)
        ]
        assert not unexpected_console, f"Unexpected console errors: {unexpected_console}"
    finally:
        proc.terminate()
        try:
            proc.wait(timeout=5)
        except Exception:
            pass
        if proc.stdout:
            proc.stdout.close()
