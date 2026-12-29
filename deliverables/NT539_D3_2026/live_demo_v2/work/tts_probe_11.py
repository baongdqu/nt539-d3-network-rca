"""Thử nghiệm các cách diễn đạt cho riêng slot 11 (live: selected) để Edge TTS chấp nhận,
chọn câu đầu tiên sinh được audio hợp lệ và ≤ 4.0s, ghi đè tts/11.mp3 + meta + chosen_11.json."""
import asyncio
import hashlib
import json
import os
import subprocess
from pathlib import Path

import edge_tts

WORK = Path(__file__).resolve().parent
VO_DIR = WORK / "voiceover"
TTS = VO_DIR / "tts"
VOICE = "vi-VN-NamMinhNeural"
PITCH = "-2Hz"

CANDIDATES = [
    "Chọn OSPF-06, Gemini Flash-Lite.",
    "Chọn ca OSPF-06 và model Gemini Flash-Lite.",
    "Chọn OSPF-06, model Flash-Lite.",
    "Đã chọn OSPF-06 và Flash-Lite.",
]


def probe(path: Path):
    try:
        r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(path)], capture_output=True, text=True)
        out = (r.stdout or "").strip()
        return float(out) if out else None
    except Exception:  # noqa: BLE001
        return None


async def try_text(text: str, tmp: Path):
    if tmp.exists():
        tmp.unlink()
    comm = edge_tts.Communicate(text, VOICE, rate="+0%", pitch=PITCH)
    await comm.save(str(tmp))
    if not tmp.exists() or tmp.stat().st_size < 5000:
        raise RuntimeError(f"empty audio size={tmp.stat().st_size if tmp.exists() else 0}")
    d = probe(tmp)
    if d is None or d <= 0.5:
        raise RuntimeError("ffprobe invalid")
    return d


async def main():
    tmp = TTS / "11.probe.mp3"
    for i, text in enumerate(CANDIDATES):
        for attempt in range(2):
            try:
                d = await try_text(text, tmp)
                print(f"T{i+1} attempt {attempt+1}: OK dur={d:.2f}s text={text!r}", flush=True)
                if d <= 4.0:
                    os.replace(tmp, TTS / "11.mp3")
                    (TTS / "11.json").write_text(json.dumps({
                        "rate": "+0%", "text_sha": hashlib.sha1(text.encode("utf-8")).hexdigest()[:12],
                        "voice": VOICE, "pitch": PITCH, "note": "live: selected", "text": text,
                    }, ensure_ascii=False), encoding="utf-8")
                    (VO_DIR / "chosen_11.json").write_text(json.dumps({"text": text, "dur": d}, ensure_ascii=False), encoding="utf-8")
                    print("CHOSEN:", text, flush=True)
                    return
                break  # audio hợp lệ nhưng dài hơn 4.0s -> thử cách diễn đạt khác
            except Exception as exc:  # noqa: BLE001
                print(f"T{i+1} attempt {attempt+1} FAIL: {type(exc).__name__}: {exc}", flush=True)
                await asyncio.sleep(3)
    print("ALL_CANDIDATES_FAILED", flush=True)


if __name__ == "__main__":
    asyncio.run(main())
