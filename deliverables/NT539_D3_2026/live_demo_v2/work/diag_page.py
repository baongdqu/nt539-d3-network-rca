from pathlib import Path
import time
from playwright.sync_api import sync_playwright

out = Path(__file__).resolve().parent / "shots"
out.mkdir(parents=True, exist_ok=True)

with sync_playwright() as p:
    browser = p.chromium.launch(
        headless=True,
        executable_path=r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
    )
    page = browser.new_page(viewport={"width": 1920, "height": 1080})
    logs = []
    page.on("console", lambda m: logs.append(f"{m.type}: {m.text}"))
    page.on("pageerror", lambda e: logs.append(f"PAGEERROR: {e}"))
    page.goto("http://localhost:8501", wait_until="domcontentloaded", timeout=60000)
    for i in range(6):
        time.sleep(4)
        print(f"--- t={4*(i+1)}s title={page.title()!r} ---", flush=True)
    page.screenshot(path=str(out / "diag.png"))
    print("TEXT:", page.inner_text("body")[:1200], flush=True)
    print("TABS:", page.locator("button[role='tab']").count(), flush=True)
    print("LOGS:", "\n".join(logs[-20:]), flush=True)
    browser.close()
