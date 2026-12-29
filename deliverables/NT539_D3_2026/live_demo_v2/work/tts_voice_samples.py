"""Tạo bộ file nghe thử giọng đọc tiếng Việt cho video (4 chất giọng + 1 file nghe liên tục)."""
import asyncio
import json
import subprocess
import sys
from pathlib import Path

WORK = Path(__file__).resolve().parent
OUT = WORK / "voice_samples"
RAW = OUT / "_raw"
RAW.mkdir(parents=True, exist_ok=True)

BODY = (
    "Ca lỗi OSPF-06: R4 cấu hình sai vùng OSPF. Sáu kiến trúc AI Agent cùng chẩn đoán "
    "trên mười hai router Containerlab thật. Ground truth là R4, lỗi OSPF, sai vùng. "
    "Bốn trong sáu kiến trúc cho kết quả đúng, còn One-Shot và V2 thì chưa."
)

VOICES = [
    {
        "id": "A", "file": "A_edge_nu_hoai_my.mp3", "kind": "edge",
        "voice": "vi-VN-HoaiMyNeural", "rate": "+0%", "pitch": "+0Hz",
        "label": "A · Nữ, trong trẻo / kể chuyện — Edge Neural Hoài My (online)",
        "intro": "Xin chào, tôi là giọng nữ của Edge Neural, tên Hoài My.",
    },
    {
        "id": "B", "file": "B_edge_nam_nam_minh.mp3", "kind": "edge",
        "voice": "vi-VN-NamMinhNeural", "rate": "+0%", "pitch": "-2Hz",
        "label": "B · Nam, trầm ấm / tin tức — Edge Neural Nam Minh (online)",
        "intro": "Xin chào, tôi là giọng nam của Edge Neural, tên Nam Minh.",
    },
    {
        "id": "C", "file": "C_windows_microsoft_an.mp3", "kind": "sapi",
        "voice": "Microsoft An",
        "label": "C · Microsoft An — giọng tiếng Việt cài sẵn Windows (offline)",
        "intro": "Xin chào, tôi là Microsoft An, giọng tiếng Việt cài sẵn trên Windows.",
    },
    {
        "id": "D", "file": "D_google_gtts_nu.mp3", "kind": "gtts",
        "label": "D · Nữ, giọng Google Dịch (gTTS, online)",
        "intro": "Xin chào, tôi là giọng nữ của Google Dịch.",
    },
]


def run(cmd, **kw):
    return subprocess.run(cmd, capture_output=True, text=True, **kw)


def probe_duration(path: Path) -> float:
    r = run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(path)])
    try:
        return round(float(r.stdout.strip()), 2)
    except Exception:
        return -1.0


async def edge_save(text: str, voice: str, rate: str, pitch: str, out: Path):
    import edge_tts
    last = None
    for attempt in range(3):
        try:
            comm = edge_tts.Communicate(text, voice, rate=rate, pitch=pitch)
            await comm.save(str(out))
            if out.exists() and out.stat().st_size > 2000:
                return
            last = "file rỗng"
        except Exception as exc:  # noqa: BLE001
            last = f"{type(exc).__name__}: {exc}"
            await asyncio.sleep(1.5)
    raise RuntimeError(last or "edge_tts failed")


def sapi_mp3(text: str, voice: str, mp3_out: Path):
    txt = RAW / "sapi_text.txt"
    txt.write_text(text, encoding="utf-8")
    wav = RAW / "sapi_raw.wav"
    ps1 = WORK / "_sapi_tts.ps1"
    ps1.write_text(
        "param([string]$TextFile,[string]$Voice,[string]$OutFile)\n"
        "Add-Type -AssemblyName System.Speech\n"
        "$s = New-Object System.Speech.Synthesis.SpeechSynthesizer\n"
        "$s.SelectVoice($Voice)\n"
        "$s.Rate = 0\n"
        "$s.SetOutputToWaveFile($OutFile)\n"
        "$text = [System.IO.File]::ReadAllText($TextFile, [System.Text.Encoding]::UTF8)\n"
        "$s.Speak($text)\n"
        "$s.SetOutputToNull()\n"
        "$s.Dispose()\n",
        encoding="utf-8-sig",
    )
    exe = "powershell"
    r = run([exe, "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", str(ps1), "-TextFile", str(txt), "-Voice", voice, "-OutFile", str(wav)])
    if r.returncode != 0 or not wav.exists():
        exe = "pwsh"
        r = run([exe, "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", str(ps1), "-TextFile", str(txt), "-Voice", voice, "-OutFile", str(wav)])
    if r.returncode != 0 or not wav.exists():
        raise RuntimeError(f"SAPI failed: rc={r.returncode} {(r.stderr or r.stdout)[-400:]}")
    c = run(["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-i", str(wav), "-ac", "1", "-ar", "44100", "-c:a", "libmp3lame", "-b:a", "160k", str(mp3_out)])
    if c.returncode != 0:
        raise RuntimeError("ffmpeg wav->mp3 failed: " + c.stderr[-400:])


def gtts_mp3(text: str, mp3_out: Path):
    from gtts import gTTS
    tts = gTTS(text=text, lang="vi", tld="com.vn", slow=False)
    tts.save(str(mp3_out))


def make_montage(files, out: Path):
    inputs = []
    for f in files:
        inputs += ["-i", str(f)]
    n = len(files)
    parts = [f"[{i}:a]aresample=48000,aformat=channel_layouts=mono,apad=pad_dur=0.7[a{i}]" for i in range(n)]
    fc = ";".join(parts) + ";" + "".join(f"[a{i}]" for i in range(n)) + f"concat=n={n}:v=0:a=1[out]"
    r = run(["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", *inputs, "-filter_complex", fc, "-map", "[out]",
             "-ar", "48000", "-c:a", "libmp3lame", "-b:a", "160k", str(out)])
    return r.returncode == 0 and out.exists()


async def main():
    metas = []
    for v in VOICES:
        mp3 = OUT / v["file"]
        if mp3.exists():
            mp3.unlink()
        text = v["intro"] + " " + BODY
        status = "ok"
        err = ""
        try:
            if v["kind"] == "edge":
                await edge_save(text, v["voice"], v.get("rate", "+0%"), v.get("pitch", "+0Hz"), mp3)
            elif v["kind"] == "sapi":
                sapi_mp3(text, v["voice"], mp3)
            elif v["kind"] == "gtts":
                gtts_mp3(text, mp3)
        except Exception as exc:  # noqa: BLE001
            status = "failed"
            err = f"{type(exc).__name__}: {exc}"
        dur = probe_duration(mp3) if mp3.exists() else -1
        size = mp3.stat().st_size if mp3.exists() else 0
        print(f"[{v['id']}] {status} {v['file']} dur={dur}s size={size}B {err}", flush=True)
        metas.append({**{k: v[k] for k in ("id", "file", "kind", "voice", "label", "intro") if k in v},
                      "rate": v.get("rate"), "pitch": v.get("pitch"),
                      "text": text, "duration_s": dur, "size_bytes": size, "status": status, "error": err})

    ok_files = [OUT / m["file"] for m in metas if m["status"] == "ok"]
    montage_ok = False
    if len(ok_files) >= 2:
        montage_ok = make_montage(ok_files, OUT / "00_nghe_thu_tat_ca_giong.mp3")
        print("montage=", montage_ok, flush=True)

    (OUT / "samples_meta.json").write_text(json.dumps({"body": BODY, "voices": metas, "montage": "00_nghe_thu_tat_ca_giong.mp3" if montage_ok else None}, ensure_ascii=False, indent=2), encoding="utf-8")
    print("DONE samples ->", OUT, flush=True)


if __name__ == "__main__":
    asyncio.run(main())
