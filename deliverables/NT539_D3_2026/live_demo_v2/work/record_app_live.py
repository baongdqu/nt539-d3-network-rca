import json
import shutil
import subprocess
import time
from pathlib import Path
from playwright.sync_api import sync_playwright

WORK_DIR = Path(__file__).resolve().parent
FRAMES_DIR = WORK_DIR / "frames"
SHOTS_DIR = WORK_DIR / "shots"
BACKUP_DIR = WORK_DIR / "backup_2arch_run"
FRAMES_DIR.mkdir(parents=True, exist_ok=True)
SHOTS_DIR.mkdir(parents=True, exist_ok=True)

SCROLL_JS = """(y) => {
    window.scrollTo({top: y, behavior: 'smooth'});
    const el = document.querySelector('[data-testid="stAppViewContainer"]') || document.querySelector('section.main');
    if (el) el.scrollTo({top: y, behavior: 'smooth'});
}"""

T0 = time.time()
TIMELINE = []


def mark(label: str) -> None:
    t = round(time.time() - T0, 2)
    TIMELINE.append({"t": t, "label": label})
    print(f"  [{t:6.1f}s] {label}", flush=True)


def shot(page, name):
    try:
        page.screenshot(path=str(SHOTS_DIR / name))
        print(f"  shot {name}", flush=True)
    except Exception as exc:  # noqa: BLE001
        print(f"  shot FAILED {name}: {exc}", flush=True)


def frame(page, idx):
    try:
        page.screenshot(path=str(FRAMES_DIR / f"f_{idx:04d}.jpg"), type="jpeg", quality=88)
    except Exception as exc:  # noqa: BLE001
        print(f"  frame {idx} failed: {exc}", flush=True)


def backup_previous_run() -> None:
    if not BACKUP_DIR.exists() and (any(SHOTS_DIR.glob("*.png")) or any(FRAMES_DIR.glob("*.jpg"))):
        BACKUP_DIR.mkdir(parents=True, exist_ok=True)
        shutil.copytree(SHOTS_DIR, BACKUP_DIR / "shots", dirs_exist_ok=True)
        shutil.copytree(FRAMES_DIR, BACKUP_DIR / "frames", dirs_exist_ok=True)
        print(f"Backed up previous 2-arch run to {BACKUP_DIR}", flush=True)


def select_all_6_architectures(page) -> None:
    ms = page.locator('[data-testid="stMultiSelect"]').first
    ms.scroll_into_view_if_needed()
    time.sleep(0.6)
    expected_keywords = ["One-Shot", "Single-Agent", "V1", "V2", "V3", "V4"]
    for _ in range(8):
        cur_txt = ms.inner_text()
        if all(k in cur_txt for k in expected_keywords):
            break
        inp = ms.locator("input").first
        inp.click()
        time.sleep(0.45)
        opts = page.locator('[role="option"]')
        if opts.count() == 0:
            break
        first_opt = opts.first.inner_text().strip()
        if not first_opt or "No results" in first_opt:
            break
        opts.first.click()
        time.sleep(0.55)
    page.keyboard.press("Escape")
    time.sleep(0.6)
    final_txt = ms.inner_text()
    print(f"  Selected architectures widget text: {final_txt!r}", flush=True)


def scroll_to_locator_top(page, loc, offset_y: int = -24) -> None:
    box = loc.bounding_box()
    if box is None:
        loc.scroll_into_view_if_needed()
        return
    page.evaluate(
        """({dy}) => {
            const el = document.querySelector('[data-testid="stAppViewContainer"]') || document.querySelector('section.main') || window;
            if (el === window) window.scrollBy(0, dy);
            else el.scrollBy(0, dy);
        }""",
        {"dy": box["y"] + offset_y},
    )


def main() -> None:
    backup_previous_run()
    for old in FRAMES_DIR.glob("f_*.jpg"):
        old.unlink(missing_ok=True)
    for old in SHOTS_DIR.glob("*.png"):
        old.unlink(missing_ok=True)

    # Giữ WSL VM sống suốt quá trình Streamlit gọi docker exec.
    keepalive = subprocess.Popen(
        ["wsl", "-d", "Ubuntu-24.04", "-u", "root", "--", "sleep", "infinity"],
        stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
    )
    browser = None
    context = None
    page = None
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(
                headless=True,
                executable_path=r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
            )
            context = browser.new_context(viewport={"width": 1920, "height": 1080})
            page = context.new_page()
            page.set_default_timeout(120000)

            print("[1/8] Opening Streamlit app.py (Full40 tab)...", flush=True)
            page.goto("http://localhost:8501", wait_until="networkidle")
            page.locator('[role="tab"]', has_text="Live Lab Experiment").first.wait_for(state="visible", timeout=60000)
            time.sleep(3.0)
            shot(page, "01_full40_top.png")
            mark("full40_loaded")

            print("[2/8] Scrolling Full40 6-Architecture Benchmark tab...", flush=True)
            for i, y in enumerate((420, 470, 0), start=2):
                page.evaluate(SCROLL_JS, y)
                time.sleep(1.5)
                if i == 2:
                    shot(page, "02_full40_benchmark.png")
            mark("full40_scrolled")

            print("[3/8] Switching to Live Lab Experiment tab...", flush=True)
            page.locator('[role="tab"]', has_text="Live Lab Experiment").first.click()
            page.get_by_role("button", name="Inject Fault & Run Live Diagnosis").wait_for(state="visible", timeout=30000)
            time.sleep(1.8)
            shot(page, "03_live_tab.png")
            mark("live_tab_visible")

            print("[4/8] Selecting OSPF-06 + Gemini + ALL 6 architectures...", flush=True)
            selectboxes = page.locator('[data-testid="stSelectbox"]')
            selectboxes.nth(0).click()
            time.sleep(0.7)
            shot(page, "04a_select_open.png")
            page.keyboard.type("OSPF-06")
            time.sleep(0.7)
            page.keyboard.press("Enter")
            time.sleep(1.2)
            selectboxes.nth(1).click()
            time.sleep(0.7)
            page.keyboard.type("gemini")
            time.sleep(0.7)
            page.keyboard.press("Enter")
            time.sleep(1.2)

            select_all_6_architectures(page)
            shot(page, "04_selected_ospf06.png")
            mark("ospf06_gemini_6arch_selected")

            print("[5/8] Clicking Inject Fault & Run Live Diagnosis...", flush=True)
            btn = page.get_by_role("button", name="Inject Fault & Run Live Diagnosis")
            btn.scroll_into_view_if_needed()
            time.sleep(0.8)
            shot(page, "05_before_click.png")
            try:
                warm = subprocess.run(
                    ["wsl", "-d", "Ubuntu-24.04", "-u", "root", "--", "docker", "exec",
                     "clab-nt539-d3-lab-H1", "ping", "-c", "1", "-W", "2", "10.2.2.20"],
                    capture_output=True, text=True, timeout=30,
                )
                print(f"  warm-up rc={warm.returncode}", flush=True)
            except Exception as exc:  # noqa: BLE001
                print(f"  warm-up failed: {exc}", flush=True)
            btn.click()
            mark("clicked_run")

            time.sleep(2.5)
            page.evaluate(SCROLL_JS, 420)
            time.sleep(2.0)
            shot(page, "06_running.png")
            print("[6/8] Waiting for live Containerlab 6-arch diagnosis & revert to finish...", flush=True)
            deadline = time.time() + 900
            frame_idx = 0
            last_frame = 0.0
            while time.time() < deadline:
                now = time.time()
                if now - last_frame >= 1.5:
                    frame_idx += 1
                    frame(page, frame_idx)
                    last_frame = time.time()
                if page.locator("text=Ground Truth Reference:").count() > 0 and page.locator("text=Ground Truth Reference:").first.is_visible():
                    mark("ground_truth_visible")
                    break
                body_txt = page.inner_text("body")
                if "Lab chưa sẵn sàng" in body_txt or "Lab đang gặp sự cố" in body_txt:
                    shot(page, "06_error_lab_unhealthy.png")
                    (SHOTS_DIR / "06_error_text.txt").write_text(body_txt, encoding="utf-8")
                    raise RuntimeError("Streamlit reported: Lab chưa sẵn sàng.")
                if "File change" in body_txt or "Always rerun" in body_txt:
                    shot(page, "06_error_file_change.png")
                    (SHOTS_DIR / "06_error_text.txt").write_text(body_txt, encoding="utf-8")
                    raise RuntimeError("Streamlit detected a source file change mid-run.")
                time.sleep(0.5)
            else:
                shot(page, "06_timeout.png")
                page.screenshot(path=str(SHOTS_DIR / "06_timeout_full.png"), full_page=True)
                (SHOTS_DIR / "06_timeout_text.txt").write_text(page.inner_text("body"), encoding="utf-8")
                raise TimeoutError("Timed out waiting for Ground Truth Reference: after 900s")
            mark(f"frames_captured={frame_idx}")
            time.sleep(2.5)
            mark("results_visible")
            try:
                (SHOTS_DIR / "app_run_page.html").write_text(page.content(), encoding="utf-8")
            except Exception as exc:  # noqa: BLE001
                print(f"  html dump failed: {exc}", flush=True)

            print("[7/8] Capturing Ground Truth, Summary Table, 3x2 Arch Pairs, and Trace...", flush=True)
            gt = page.get_by_text("Ground Truth Reference:").first
            scroll_to_locator_top(page, gt, offset_y=-30)
            time.sleep(1.6)
            shot(page, "07_results_top.png")

            cards = page.locator(".result-card")
            card_count = cards.count()
            print(f"  Found {card_count} result-card elements", flush=True)
            if card_count >= 1:
                scroll_to_locator_top(page, cards.nth(0), offset_y=-24)
                time.sleep(1.4)
                shot(page, "08_results_pair1.png")
            if card_count >= 3:
                scroll_to_locator_top(page, cards.nth(2), offset_y=-24)
                time.sleep(1.4)
                shot(page, "09_results_pair2.png")
            if card_count >= 5:
                scroll_to_locator_top(page, cards.nth(4), offset_y=-24)
                time.sleep(1.4)
                shot(page, "10_results_pair3.png")

            traces = page.locator(".turn-card")
            if traces.count() > 0:
                scroll_to_locator_top(page, traces.last, offset_y=-160)
                time.sleep(1.4)
                shot(page, "11_results_trace.png")
            mark("results_scrolled")

            print("[8/8] Saving page text dump...", flush=True)
            text = page.inner_text("body")
            (SHOTS_DIR / "app_run_text.txt").write_text(text, encoding="utf-8")
            mark("done")
            context.close()
            browser.close()
            context = None
            browser = None
    finally:
        if context is not None:
            try:
                context.close()
            except Exception:
                pass
        if browser is not None:
            try:
                browser.close()
            except Exception:
                pass
        keepalive.terminate()
        (SHOTS_DIR / "timeline.json").write_text(json.dumps(TIMELINE, ensure_ascii=False, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
