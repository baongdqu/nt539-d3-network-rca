import time
from pathlib import Path
from playwright.sync_api import sync_playwright

WORK = Path(__file__).resolve().parent
with sync_playwright() as p:
    b = p.chromium.launch(headless=True, executable_path=r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe")
    pg = b.new_page(viewport={"width": 1920, "height": 1080})
    pg.goto("http://localhost:8501", wait_until="networkidle", timeout=90000)
    pg.locator('[role="tab"]', has_text="Live Lab Experiment").first.wait_for(state="visible", timeout=60000)
    pg.locator('[role="tab"]', has_text="Live Lab Experiment").first.click()
    btn = pg.get_by_role("button", name="Inject Fault & Run Live Diagnosis")
    btn.wait_for(state="visible", timeout=30000)
    time.sleep(2)
    btn.click()
    print("clicked", flush=True)
    time.sleep(45)
    txt = pg.inner_text("body")
    (WORK / "probe_app_text.txt").write_text(txt, encoding="utf-8")
    print("GT=", "Ground Truth Reference:" in txt, "UNHEALTHY=", "Lab chưa sẵn sàng" in txt, flush=True)
    print("TAIL=", txt[-600:].replace("\n", " | "), flush=True)
    pg.screenshot(path=str(WORK / "probe_app_shot.png"))
    b.close()
