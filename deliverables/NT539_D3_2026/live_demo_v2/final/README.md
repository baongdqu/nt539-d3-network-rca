# Video demo — 6 kiến trúc RCA trên ca lỗi thật OSPF-06 + giao diện app.py chạy live

- **Tệp video:** `NT539_D3_live_demo_6arch_app_1080p.mp4` (11.06 MB)
- **Thời lượng:** 04:58 (298.8 giây; ffprobe đo được 298.800000s) · **Độ phân giải:** 1920×1080 · **FPS:** 30 · **Codec:** H.264 High · **Pixel format:** yuv420p
- **Âm thanh:** không có (audio streams = 0) — video **không thuyết minh**, chỉ có phụ đề/chú thích chữ tiếng Việt (overlay) và chữ sẵn có trên giao diện app
- **SHA-256:** `f38426509c0eb757d03ade5a953b18587d13e6e660f6d4f048dcec9ed4382e66`
- **Ngày dựng:** 29/12/2026 (múi giờ Asia/Saigon)

## 1. Mạch nội dung & mốc thời gian

| Thời gian | Phân đoạn |
|---|---|
| 00:00 – 00:08 | Slide 00 · Tiêu đề: 6 kiến trúc AI Agent chẩn đoán gốc lỗi mạng thật |
| 00:08 – 00:30 | Slide 01 · Kịch bản & lỗi thật OSPF-06 (R4 cấu hình sai OSPF area) |
| 00:30 – 00:50 | Slide 02 · Input cho AI: alert, 7 read-only tool, contract 6 trường |
| 00:50 – 01:10 | Slide 03 · Sáu kiến trúc & luồng chạy (One-Shot → V4 Relay) |
| 01:10 – 01:32 | Slide 04 · Luồng chạy thực tế — tool trace thật từ live_6arch_results.json |
| 01:32 – 01:44 | Slide 05 · Giới thiệu đoạn demo giao diện app.py chạy live |
| 01:44 – 01:50 | LIVE · Thẻ tiêu đề đoạn demo app.py trên web |
| 01:50 – 01:55 | LIVE · Ảnh chụp tab Full40 (480 ô đã khóa) |
| 01:55 – 02:00 | LIVE · Ảnh chụp phần benchmark & tài nguyên tab Full40 |
| 02:00 – 02:04 | LIVE · Ảnh chụp tab Live Lab Experiment |
| 02:04 – 02:06 | LIVE · Mở danh sách kịch bản, chọn OSPF-06 |
| 02:06 – 02:11 | LIVE · Đã chọn OSPF-06 + google/gemini-3.5-flash-lite + đủ 6 kiến trúc (One-Shot → V4 Relay) |
| 02:11 – 02:14 | LIVE · Alert ca OSPF-06, sẵn sàng bấm chạy |
| 02:14 – 02:19 | LIVE · Vừa bấm Inject Fault & Run Live Diagnosis |
| 02:19 – 02:35 | LIVE · Timelapse 235 ảnh JPEG thật của phần chờ ~443 giây (tua ~28×) |
| 02:35 – 02:42 | LIVE · Kết quả thật lượt này: Ground Truth + cặp đầu tiên (Single-Agent vs V4 Relay) |
| 02:42 – 02:50 | LIVE · Cặp 1/3: Single-Agent ReAct (FAIL) vs Multi-Agent V4 Relay (PASS) |
| 02:50 – 02:59 | LIVE · Cặp 2/3: One-Shot Full Dump (FAIL) vs Multi-Agent V1 LangGraph (PASS) |
| 02:59 – 03:07 | LIVE · Cặp 3/3: Multi-Agent V2 (PASS) vs Multi-Agent V3 Parallel Panel (FAIL) |
| 03:07 – 03:14 | LIVE · Multi-Agent Coordination Trace (V4 Relay: Surveyor → Analyst → Red-Team) |
| 03:14 – 03:22 | GHI CHÚ · Hai lượt gọi độc lập: kết quả web (3/6 PASS) vs CLI (4/6 PASS), báo cáo trung thực |
| 03:22 – 03:40 | Slide 06 · Output AI trả về trên lượt live CLI (JSON V4 Relay đúng strict) |
| 03:40 – 04:00 | Slide 07 · Tổng hợp chạy live 6 kiến trúc (bảng thật, 4/6 strict PASS) |
| 04:00 – 04:22 | Slide 08 · Benchmark full40: 6 × 40 × 2 model = 480 ô đã khóa |
| 04:22 – 04:44 | Slide 09 · Tài nguyên & kiểm toán đầu ra |
| 04:44 – 04:58 | Slide 10 · Kết luận & phạm vi (0/10 so sánh sống sót hiệu chỉnh Holm/Bonferroni) |

Mạch kể: **Kịch bản & lỗi thật → Input cho AI → Luồng 6 kiến trúc → Demo app.py live trên web → Output có được → Bảng live 6 kiến trúc → Benchmark full40 480 ô → Tài nguyên/kiểm toán → Kết luận & phạm vi.**

## 2. Nguồn dữ liệu và tính xác thực

### 2.1. Live 6 kiến trúc trên ca OSPF-06 (CLI, Containerlab thật)
- Script: `work/run_live_6arch.py` → `work/live_6arch_results.json` + `work/live_6arch_terminal.log` (SHA-256 ở mục 5).
- Lab: 12 container FRRouting chạy trên WSL `Ubuntu-24.04` (Containerlab `clab-nt539-d3-lab`), model `google/gemini-3.5-flash-lite`, ca `OSPF-06` (ground truth `R4` · `OSPF_Error` / `Wrong_Area`).
- Bằng chứng lab trước–sau: baseline `H1→H2` ping OK; sau khi tiêm lỗi `ping` 100% packet loss (`rc=1`); sau khi chạy xong app/script tự revert, `lab_health_check=True`.

| Kiến trúc | Dự đoán | Strict Joint | Tool calls | Tokens | Chi phí (ước tính) | Latency |
|---|---|---:|---:|---:|---:|---:|
| One-Shot | R5 / Physical_Link | FAIL | 0 | 26.981 | $0.008926 | 5.511 s |
| Single-Agent ReAct | R4 / OSPF_Error | PASS | 11 | 60.788 | $0.019427 | 29.410 s |
| Multi-Agent V1 (LangGraph) | R4 / OSPF_Error | PASS | 12 | 26.064 | $0.011944 | 21.397 s |
| Multi-Agent V2 (Evidence) | R6 / OSPF_Error | FAIL | 8 | 32.333 | $0.012525 | 24.638 s |
| Multi-Agent V3 (Panel) | R4 / OSPF_Error | PASS | 12 | 65.450 | $0.023454 | 21.458 s |
| Multi-Agent V4 (Relay) | R4 / OSPF_Error | PASS | 10 | 73.541 | $0.025349 | 32.291 s |

### 2.2. App.py chạy live trên web (http://localhost:8501) — ảnh chụp & timelapse thật (đủ 6 kiến trúc)
- Công cụ: `work/record_app_live.py` (Playwright + Microsoft Edge headless, viewport 1920×1080) điều khiển app Streamlit thật, chọn `OSPF-06`, model `google/gemini-3.5-flash-lite`, chọn đủ cả **6 kiến trúc** (`One-Shot`, `Single-Agent`, `V1`, `V2`, `V3 Panel`, `V4 Relay`), bấm *Inject Fault & Run Live Diagnosis*.
- **Lượt dùng trong video (`work/shots/`):** app kiểm tra lab, gieo lỗi `OSPF-06` thật, chạy lần lượt đủ 6 kiến trúc, chấm điểm và tự revert lab (log `work/lab_health_debug.log`: health `True` trước khi gieo; `True` lại sau revert). `Ground Truth Reference` hiện sau **~443 giây** (`486.24s - 42.93s`) kể từ lúc bấm; **235 ảnh JPEG** liên tiếp được chụp trong lúc chờ và dựng thành timelapse 16 giây.
- **Kết quả thật hiển thị trên app lượt này:** Ground Truth `R4 · OSPF_Error / Wrong_Area`; **3/6 kiến trúc đạt `STRICT JOINT: PASS`**:
  - Single-Agent ReAct: **FAIL** — ✗ Top-1 Device (`R6 / OSPF_Error / neighbor_down`); 65.865 tokens, 57.35s, 11/12 tool, $0.0207, Failure Mode `Context_Bloat`.
  - Multi-Agent V4 (Hierarchical Relay): **PASS** (`UPHELD`) — ✓ `R4 / OSPF_Error / wrong_area`; 74.425 tokens, 104.50s, 10/12 tool, $0.0260.
  - One-Shot Full Dump: **FAIL** — ✗ `R5 / Physical_Link / link_down`; 26.760 tokens, 27.10s, 0/12 tool, $0.0085, Failure Mode `Context_Bloat`.
  - Multi-Agent V1 (LangGraph): **PASS** — ✓ `R4 / OSPF_Error / Area_Mismatch`; 33.337 tokens, 83.55s, 12/12 tool, $0.0137.
  - Multi-Agent V2 (Evidence-Grounded): **PASS** (`APPROVED`) — ✓ `R4 / OSPF_Error / area_mismatch`; 54.016 tokens, 70.21s, 12/12 tool, $0.0192.
  - Multi-Agent V3 (Parallel Panel): **FAIL** — ✗ `R2 / OSPF_Error / missing_redistribution`; 57.755 tokens, 45.88s, 12/12 tool, $0.0213, Failure Mode `Infinite_Loop`.
- **Trung thực:** đây là kết quả thực của lần gọi model đó. Kết quả khác với bảng CLI (4/6 PASS) vì mỗi lần gọi LLM là một mẫu sinh ngẫu nhiên khác nhau — video **có thẻ ghi chú trung thực** giải thích rõ và không chọn lọc kết quả. Ảnh chụp trong video là nguyên trạng màn hình (`work/shots/07_results_top.png`, `08_results_pair1.png`, `09_results_pair2.png`, `10_results_pair3.png`, `11_results_trace.png`, text `app_run_text.txt`, HTML `app_run_page.html`).

### 2.3. Benchmark full40 — 480 ô đã khóa (đọc tĩnh, không chạy lại model trong video)
- Nguồn: `results/arch_compare/full40_six_systems_v1.jsonl` + `report_tables.md` (SHA-256 ở mục 5).
- Strict Joint /40 (Gemini 3.5 Flash-Lite / Nano): One-Shot **52,5% / 32,5%** · Single **47,5% / 15,0%** · V1 **42,5% / 25,0%** · V2 **40,0% / 12,5%** · V3 **60,0% / 17,5%** · **V4 Relay 70,0% / 35,0%**.
- V4 vs Single: Gemini +22,5 điểm %, p thô 0,0352 → p Holm 0,3516; Nano +20,0 điểm %, p thô 0,0574 → p Holm 0,4590. **Không có so sánh nào trong 10 so sánh đạt 0,05 sau hiệu chỉnh Holm/Bonferroni** → chỉ là tín hiệu khám phá, không kết luận nhân quả. Thông điệp này được giữ nguyên trong video (slide 08, 10).

## 3. Cách dựng & tái lập

```powershell
python -u -X utf8 deliverables/NT539_D3_2026/live_demo_v2/work/build_slides.py      # 11 slide PNG 1920×1080 (Playwright/Edge headless)
python -u -X utf8 deliverables/NT539_D3_2026/live_demo_v2/work/record_app_live.py    # quay app.py live (ảnh chụp PNG + chuỗi JPEG thật)
python -u -X utf8 deliverables/NT539_D3_2026/live_demo_v2/work/build_video.py       # phủ caption tiếng Việt (PIL) + ghép + ffmpeg libx264
python -u -X utf8 deliverables/NT539_D3_2026/live_demo_v2/work/qa_video.py          # ffprobe, giải mã toàn bộ, trích frame QA, SHA-256
```

- **Mã hoá:** `ffmpeg -f concat -i work/concat_list.txt -vf fps=30,format=yuv420p -c:v libx264 -preset medium -crf 18 -pix_fmt yuv420p -movflags +faststart -an -t 298.780` → tổng 298.8 giây, không stream âm thanh. Tham số `-t 298.780` cắt phần đuôi bị concat demuxer kéo dài thêm ở ảnh lặp cuối.
- **Thay đổi kỹ thuật nhỏ trong `src/lab_exec.py`:** `lab_health_check()` nới timeout mỗi lệnh WSL `ping/wget/traceroute` từ 6/6/8 s → 15 s → **30 s**; thêm `_health_dbg()` chỉ ghi log khi biến môi trường `NT539_HEALTH_DEBUG_LOG` được đặt (mặc định tắt). Không thay đổi logic kiểm tra (ping H1→H2, wget HTTP 80, traceroute đủ 3 hop `10.12.0.2`, `10.24.0.2`, `10.46.0.2`). Lý do: khi máy bận (Edge ghi video VP8 1080p + render Streamlit), một lệnh `wsl docker exec` mất >30 s → app báo nhầm *Lab chưa sẵn sàng*. Giải pháp cuối: bỏ ghi VP8, thay bằng chụp ảnh JPEG thật theo thời gian (nhẹ CPU hơn nhiều), giữ timeout 30 s làm biên an toàn.

## 4. Giới hạn & diễn giải

- **Không thuyết minh/không tiếng:** đúng yêu cầu; chỉ chữ overlay tiếng Việt + nội dung sẵn có trên giao diện (tiếng Anh/tiếng Việt lẫn theo app).
- **Đoạn demo app.py là ảnh chụp + timelapse, không phải bản ghi hình liên tục:** các thao tác được minh hoạ bằng ảnh chụp màn hình thật theo đúng thứ tự thực hiện; phần chờ ~443 s hiển thị dưới dạng 235 frame JPEG thật tua ~28× còn 16 s. Điều này được ghi rõ ngay trên slide 05 và trong caption của timelapse — không ngụ ý giữ nguyên thời gian thực.
- **Khác biệt web vs CLI** đã được thẻ *Ghi chú trung thực* giải thích; không sửa kết quả, không chọn lọc.
- **Chi phí** là ước tính từ usage metadata, không phải hóa đơn; chưa gồm công sức tạo dump cho One-Shot.
- **Benchmark** chỉ là khám phá (0/10 so sánh sống sót hiệu chỉnh); không suy luận nhân quả, không khái quát ngoài 40 ca và 2 model.

## 5. Kiểm toán tệp & SHA-256

| Tệp | Kích thước | SHA-256 |
|---|---:|---|
| `deliverables/NT539_D3_2026/live_demo_v2/final/NT539_D3_live_demo_6arch_app_1080p.mp4` | 11.06 MB | `f38426509c0eb757d03ade5a953b18587d13e6e660f6d4f048dcec9ed4382e66` |
| `deliverables/NT539_D3_2026/live_demo_v2/final/NT539_D3_live_demo_6arch_app_1080p_voice.mp4` | (thiếu) | — |
| `deliverables/NT539_D3_2026/live_demo_v2/final/VOICEOVER_PLAN.md` | 11.9 KB | `4798b51c3868ac2049bbc2a57bd83c64f1602cdb138600a7110747144f250560` |
| `deliverables/NT539_D3_2026/live_demo_v2/work/voiceover/narration_script.json` | 13.3 KB | `a4079f42c55dfd99d365de58dc104f93397e23f333e6944bc7e5cec6bf260fa1` |
| `deliverables/NT539_D3_2026/live_demo_v2/work/voiceover/voiceover_mix.wav` | 26.35 MB | `07a534326bba94cf80aa784ed54bc217fe4abc9ef61c6271800e68b2a8575f0c` |
| `deliverables/NT539_D3_2026/live_demo_v2/work/voiceover/qa_voice_report.json` | 13.3 KB | `bb53abdce768bbe3a1d8f0c97b8ec85ea424182412ef6f832f1b5a04975dc62f` |
| `deliverables/NT539_D3_2026/live_demo_v2/work/build_voiceover.py` | 16.0 KB | `bc0ea1f063cf43ba8e541a8e445eefe1c53787497fc43297b2cf47b2dd14ff37` |
| `deliverables/NT539_D3_2026/live_demo_v2/work/qa_voiceover.py` | 7.4 KB | `56ca8abb4feaf07452ebf3ce69d8c4bef1f7a963baaa11919a86085ebe15ca3e` |
| `deliverables/NT539_D3_2026/live_demo_v2/work/tts_voice_samples.py` | 6.5 KB | `544b14cac45e0d27c4ab5b8a383069ecc8ca4940bb48d56188a9ed8c55d5f5db` |
| `deliverables/NT539_D3_2026/live_demo_v2/work/voiceover_plan.py` | 14.2 KB | `8b7a5f7cee079a0fa43e4acc04496eaa244a63ad7d661d1e6fa8202815ff1c82` |
| `deliverables/NT539_D3_2026/live_demo_v2/work/voice_samples/00_nghe_thu_tat_ca_giong.mp3` | 2.06 MB | `7b98e2b1fed7302c2b1fcf60e867383db9ec45274cd29209e8c7a2f55fbf4aa5` |
| `deliverables/NT539_D3_2026/live_demo_v2/work/live_6arch_results.json` | 103.7 KB | `3ad303dfb55bc8bec503714dd2bb9caf4d65734fd91a30731f71f452c45f174b` |
| `deliverables/NT539_D3_2026/live_demo_v2/work/live_6arch_terminal.log` | 2.8 KB | `5aec26af7041e434a2e2bdae2dc9207fedd74091ca675b54d4bf4fdc0038dc8a` |
| `results/arch_compare/full40_six_systems_v1.jsonl` | 9.57 MB | `88a978b7ce536d188a080f2d2992c5c6f57ec6452a678d14f5eeadbbfa0811f8` |
| `deliverables/NT539_D3_2026/live_demo_v2/work/shots/app_run_text.txt` | 24.3 KB | `81a955c5284f3bd82b8b9beb071c9b64fbc627a3bd647152f565733f673601db` |
| `deliverables/NT539_D3_2026/live_demo_v2/work/shots/app_run_page.html` | 281.2 KB | `ccb3067fbb9babec9b23d712dc25ebcd55ce2d39e6ffdc4ce5ba80315db66ceb` |
| `deliverables/NT539_D3_2026/live_demo_v2/work/shots/timeline.json` | 0.6 KB | `b8466bfee447a724eb5f45b6a9e955d9aea4bbb079002fec0e32d56f155ea296` |
| `deliverables/NT539_D3_2026/live_demo_v2/work/run1_ok/shots/app_run_text.txt` | 6.2 KB | `a973440ca801f2194bc47e1f962043dc3cad62756e0feaa6689890fcc89a9ce4` |
| `deliverables/NT539_D3_2026/live_demo_v2/work/slides/slides_meta.json` | 2.8 KB | `b183bf5f34ecabb1fd47609a433e1a8c7b6d3afebdff61d07180e3fecd103dbd` |
| `deliverables/NT539_D3_2026/live_demo_v2/work/build_slides.py` | 37.7 KB | `914b94f266efd11f26ea528f78434e80cc690c6abe931c691fe4332769b27154` |
| `deliverables/NT539_D3_2026/live_demo_v2/work/record_app_live.py` | 10.8 KB | `a4fb5cd0f1c78af33ca0909557b313c6d012545d714acb0201caecf2f044cdd1` |
| `deliverables/NT539_D3_2026/live_demo_v2/work/build_video.py` | 17.9 KB | `462a52133f44772475eb0e68b18d615eb7f74edee03aae36879bd1d81f8bc3e0` |
| `deliverables/NT539_D3_2026/live_demo_v2/work/qa_video.py` | 3.3 KB | `14fb147afbe9b454b6b77930480641a1d7310949e9c9be19c1cb9c1e327762eb` |
| `deliverables/NT539_D3_2026/live_demo_v2/work/qa/qa_report.json` | 7.7 KB | `15fd9fac2744b2d6ec7c4e4489e1e608971ad6c49b3944f79e8c104485ea745f` |

### Kết quả QA video (`work/qa/qa_report.json`)

- Giải mã toàn bộ bằng `ffmpeg -v error -i ... -f null -`: **rc=0**, stderr: `(rỗng)`.
- Video stream: `h264` / `High` / `1920×1080` / `yuv420p` / avg_frame_rate `30/1` / nb_frames `8964` / duration `298.800000`.
- Số luồng audio: **0** · Số luồng video: **1**.
- Frame QA trích tại midpoint từng phân đoạn: `work/qa/*.png` (xem bảng `timeline_frames` trong `qa_report.json`).

Không nên can thiệp vào nhân quả của người khác.
