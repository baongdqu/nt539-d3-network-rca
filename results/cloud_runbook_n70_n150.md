# Runbook bàn giao — mở rộng benchmark N70/N150 trên Azure

Cập nhật sau khi lượt **N150 cuối hoàn tất ngày 2026-12-26 (UTC)** và hạ tầng đã được dọn. Đây là ghi chú vận hành nội bộ, không chứa khóa/token; các lệnh dưới đây vừa ghi lại quy trình đã dùng, vừa có thể tái sử dụng cho một lần chạy sạch được người dùng cho phép sau này.

## 1. Trạng thái cuối

| Quy mô | Deploy sạch | Verify lỗi thật | Benchmark | Kết luận |
|---|---:|---:|---|---|
| N10 | 12 container | 40/40 PASS | 240/240 dòng; 240 trả lời; 0 lỗi API | Baseline mặc định, giữ nguyên |
| N70 trên Azure | 72 container | 40/40 PASS | 240/240 dòng; 240 trả lời; 0 lỗi API | Hoàn tất, đã tải/validate/phân tích |
| N150 trên Azure | 152 container | 40/40 PASS | 240/240 dòng thô; **200 trả lời; 40 lỗi API** | Runner kết thúc tự nhiên; đủ dòng cuối nhưng **không phải ma trận cân bằng 240 câu trả lời** |

- **N10:** `results/benchmark_runs_n10.jsonl` đủ 240 khóa duy nhất, 0 lỗi; giữ nguyên toàn bộ baseline/N10.
- **N70:** `results/benchmark_runs_n70.jsonl` (1.544.461 byte, SHA-256 `519249899552ff286f55bfbf0a2746fbed67506918dd408858084f0c91e1f5d7`), đủ 240 dòng, 0 lỗi; tổng chi phí ghi trong raw **$5,238212**. Validate `results/n70_dataset_validation.txt`; phân tích `results/n70_analysis/`. Strict Joint One-Shot 32,5% (Nano) và 57,5% (Gemini); Multi 20,0%/47,5%; Single 10,0%/35,0%. McNemar Single–Multi p=0,3438 (Nano), p=0,3018 (Gemini), chưa có ý nghĩa ở 0,05.
- **N150 final:** chạy sạch từ đầu, runner PID 71041 kết thúc tự nhiên; raw `results/benchmark_runs_n150.jsonl` (**240 dòng, 240 khóa duy nhất, 40 ca, mỗi ô 40 dòng**), CSV `results/benchmark_runs_n150.csv`, log `results/benchmark_n150_cloud.log` (324 dòng, 40 mục lỗi, kết thúc lưu thành công). Validate: `INTEGRITY_OK True`; **200 câu trả lời, 40 lỗi API**. Tóm tắt chính/phân biệt lỗi: `results/n150_error_aware_summary.md`; số liệu tự động: `results/n150_analysis/`.
- **40 lỗi của N150 final:** tất cả thuộc `openai/gpt-5.4-nano-2026-03-17`, hệ `oneshot`, đúng 40/40 ca; mỗi lỗi HTTP 400 `context_length_exceeded`, token đầu vào **292.133–294.275** vượt giới hạn cấu hình **272.000**. Không có prediction; usage/chi phí ghi nhận 0; tool 0; latency trung bình 2,61 s là thời gian yêu cầu bị từ chối. **Không phải câu trả lời sai hay accuracy 0%**; là lỗi tương thích đầu vào của một ô, nên ô đó ghi **N/A** về năng lực. Không có lỗi HTTP 403; năm ô còn lại 0 lỗi.
- **Cách đọc analyzer:** script tự động giữ đủ 240 dòng và theo quy ước all-attempt chấm dòng lỗi như lượt thất bại, nên bảng tự động ghi `strict_joint_pct=0.0` cho Nano One-Shot. Đó chỉ là tỷ lệ qua chấm theo quy ước, không phải accuracy; `strict_joint_answered_pct` là N/A cho ô không có phản hồi. Nhãn `Tool_Or_Parse_Error:40` cũng là nhãn quy ước của analyzer, không phải công cụ/parse hỏng. Không xếp hạng đủ ba kiến trúc Nano và không diễn giải N70→N150 là “giảm accuracy”.
- **Kết quả trong năm ô đo được:** Gemini Strict Joint One-Shot 47,5% > Single 37,5% > Multi 35,0%; Top-1 cao nhất Multi 62,5%; Root Cause One-Shot và Multi cùng 62,5%. Nano Single 15,0% > Multi 12,5%, One-Shot N/A. Gemini One-Shot trung bình 357.913 token, $0,10782, 4,38 s; Multi 32.143 token, $0,01269, 22,09 s. McNemar Single–Multi: Nano p=1,0, Gemini p=1,0. Lưu ý thiết kế One-Shot nhận dump toàn mạng nên latency không so trực tiếp với hệ gọi tool; Verifier chỉ mô tả, có selection bias.
- **Mẫu gián đoạn lịch sử vẫn giữ riêng:** `results/benchmark_runs_n150_interrupted_quota.jsonl` (60 dòng, 22 trả lời, 38 lỗi API: 3 lỗi 400 + 35 lỗi 403) và log `results/benchmark_n150_cloud_interrupted_quota.log`; không trộn, không dùng để xếp hạng hay accuracy. Pilot N10/N70/N150 local n=5 chỉ là lịch sử, không thay kết quả đầy đủ.

## 2. Hạ tầng, an toàn và trạng thái dọn dẹp

- Resource group **`nt539-rca-rg`**, VM **`nt539-rca-vm`**, eastasia, Standard_B4ms (4 vCPU/15 GiB), Ubuntu 24.04.5; IP công khai lần chạy cuối `20.24.224.32`. Không đụng `rg-dsh-standby`, không xóa resource group/ổ đĩa trong lúc benchmark và bàn giao ban đầu. **Sau bàn giao, ngày 26-12, người dùng đã yêu cầu và xác nhận xóa toàn bộ `nt539-rca-rg`; xem Mục 7.**
- **Đã dọn cuối (trạng thái lúc kết thúc benchmark):** `containerlab destroy` trên N150 ghi `DESTROY_EXIT=0`, SSH exit 0, **còn 0 container**; log tải về `results/destroy_n150_cloud.log` khớp SHA-256 với bản remote. Lệnh `az vm deallocate` kết thúc exit 0; kiểm tra sau đó báo `powerState: "VM deallocated"`, IP vẫn được giữ trên tài nguyên đã dừng. Tại thời điểm đó không còn runner, SSH/SCP hay tunnel tạm đang hoạt động. Sau đó toàn bộ resource group đã được xóa sạch theo yêu cầu mới; xem Mục 7.
- Ổ đĩa giữ `~/nt539`, `.venv`, Docker/containerlab, image `nt539-frr:10.3.1`, mã nguồn, raw và log. Muốn tái sử dụng phải được người dùng cho phép và khởi động lại VM theo lệnh ở Mục 4; không để nền tự động.
- SSH khi VM bật: `azureuser@20.24.224.32`, khóa local `C:\Users\s3cr3t\.ssh\id_ed25519`, `known_hosts` riêng `results/cloud_known_hosts`. Không ghi khóa/token thật vào repo, log hoặc tài liệu.
- Proxy local hiện hữu: `http://127.0.0.1:8789/v1`; không kill, không thay thế, không đổi account/provider/model/khóa. `OPENAI_API_KEY=local-auto-refresh` chỉ là tên giả để proxy local dùng cơ chế tự làm mới, không phải khóa thật. Trên cloud, tunnel ngược SSH `-R 127.0.0.1:8789:127.0.0.1:8789` cho runner gọi proxy local; tunnel đã đóng cùng VM.
- Tuyệt đối không né quota: không đổi khóa/account, không mua/top-up, không dùng quota kênh khác. Chỉ một lượt cloud hoặc mục đích sử dụng khác mới cần người dùng quyết định.

## 3. Quota và hạch toán — quan sát cuối

Proxy `/quota.json` (không phải `/quota`) lúc `2026-12-26T06:19:47.909167Z`, ngay sau lượt N150 final, ghi `kaggle.ok=true`:

| Chu kỳ | Đã dùng | Hạn mức | Còn lại | Ghi chú |
|---|---:|---:|---:|---|
| Daily (Kaggle) | $5,8656 | $10 | $4,1344 | 58,66%; reset dự kiến `2026-12-27T04:06:46.5558617Z` |
| Monthly (Kaggle) | $66,5565 | $100 | $33,4435 | 66,56%; reset `2027-01-11T23:44:40.1678647Z` |

- **Hai nguồn hạch toán khác nhau:** tổng trường chi phí trong raw N150 của 200 lượt trả lời là **$6,543384** (tổng ước tính từng lượt; dòng lỗi API ghi 0). Số $5,8656 daily là mức proxy quan sát cho tài khoản/chu kỳ, có thể gồm hoạt động trước lượt N150. Không đồng nhất, không suy đổi hay ép hai số bằng nhau, không khẳng định toàn bộ mức sử dụng daily chỉ do N150.
- Trong lượt cuối không có HTTP 403. Hồ sơ quota lịch sử ngày 25/12: lúc 18:00:05Z daily đã dùng $9,9998/$10 còn $0,0002, monthly dùng $60,6908/$100 còn $39,3092; mẫu gián đoạn có 35 lỗi 403. Đây là lịch sử nguyên nhân dừng cũ, không phải trạng thái hiện tại.
- Kiểm tra read-only nếu proxy đang chạy:

```powershell
Invoke-RestMethod http://127.0.0.1:8789/quota.json |
  Select-Object updatedAt, @{n='kaggle';e={$_.kaggle.periods}} | ConvertTo-Json -Depth 6
curl.exe -sS http://127.0.0.1:8789/health
```

- Trước một lần chạy sạch mới cần người dùng cho phép, kiểm tra `kaggle.ok=true`, quota còn đủ một cách hợp lý cho chi phí dự kiến và không giả định $10 daily chắc chắn đủ 240 lượt. N150 thực tế tốn $6,543384 theo raw; N70 tốn $5,238212. Nếu cạn giữa chừng, dừng an toàn, lưu raw dở dang riêng, dọn lab/deallocate và báo cáo trung thực.

## 4. Quy trình đã thực hiện / tái sử dụng cho lượt sạch kế tiếp

### 4.1 Bật VM và kiểm tra (chỉ khi được phép chạy mới)

```powershell
az vm start -g nt539-rca-rg -n nt539-rca-vm
az vm show -d -g nt539-rca-rg -n nt539-rca-vm --query "{power:powerState,ip:publicIps,size:hardwareProfile.vmSize}" -o json
$key="$env:USERPROFILE\.ssh\id_ed25519"; $kh=(Join-Path (Get-Location) 'results\cloud_known_hosts')
& ssh -i $key -o StrictHostKeyChecking=accept-new -o UserKnownHostsFile="$kh" -o ConnectTimeout=15 azureuser@20.24.224.32 'cd ~/nt539 && docker ps -aq | wc -l && .venv/bin/python --version'
```

Chờ VM boot/SSH sẵn sàng; thay IP nếu đổi. Số container phải là `0` trước deploy sạch.

### 4.2 Reverse tunnel trong background job có quản lý

```powershell
& ssh -i $key -o StrictHostKeyChecking=accept-new -o UserKnownHostsFile="$kh" -ServerAliveInterval=20 -ServerAliveCountMax=3 -o ExitOnForwardFailure=yes -o LogLevel=ERROR -N -R 127.0.0.1:8789:127.0.0.1:8789 azureuser@20.24.224.32 *> (Join-Path (Get-Location) 'results\cloud_llm_tunnel.log')
```

Chạy bằng cơ chế background job của agent, ghi lại job id; không chiếm terminal. Kiểm tra proxy local và remote gọi được. Không mở tunnel thứ hai.

### 4.3 Deploy sạch N150 152 container và verify 40/40

```powershell
& ssh -i $key -o StrictHostKeyChecking=accept-new -o UserKnownHostsFile="$kh" -o ConnectTimeout=15 azureuser@20.24.224.32 'cd ~/nt539/lab/scales/n150 && containerlab deploy -t topology.clab.yml --reconfigure > ../../../logs/deploy_n150_cloud.log 2>&1; echo deploy_exit=$?; docker ps -q | wc -l'
```

Kỳ vọng exit 0, **152 container** (150 router + H1/H2), health check primary path trên H1 đạt (ping HTTP `10.2.2.20`, traceroute có `10.12.0.2`, `10.24.0.2`, `10.46.0.2`). Không chạy benchmark nếu health fail.

```powershell
& ssh -i $key -o StrictHostKeyChecking=accept-new -o UserKnownHostsFile="$kh" azureuser@20.24.224.32 'cd ~/nt539 && nohup .venv/bin/python scripts/verify_faults.py --start 1 --end 40 --lab-dir lab/scales/n150 > logs/verify_n150_cloud.log 2>&1 & echo $! > logs/verify_n150.pid'
```

Theo dõi log; chỉ tiếp tục khi có `Summary (1..40): 40/40 passed.` và verify kết thúc. Lần cuối OSPF-05 tự redeploy một lần rồi PASS; đây là verify hạ tầng, không phải accuracy RCA. Tải log về `results/verify_faults_n150_full_cloud.log`.

### 4.4 Chạy raw N150 mới (không resume file lỗi)

Trước khi chạy bảo đảm không có file raw/CSV/log đích cũ từ lượt dở dang. Với kho hiện tại, raw/CSV/log final đã được tải và giữ; nếu tái sử dụng phải đặt tên mới hoặc archive riêng có chủ đích. Không resume file có lỗi vì `load_completed_keys` chỉ coi dòng `error` rỗng là xong, sẽ retry lỗi rồi append vượt 240 dòng.

```powershell
& ssh -i $key -o StrictHostKeyChecking=accept-new -o UserKnownHostsFile="$kh" azureuser@20.24.224.32 'cd ~/nt539 && nohup env OPENAI_BASE_URL=http://127.0.0.1:8789/v1 OPENAI_API_KEY=local-auto-refresh PYTHONUNBUFFERED=1 NT539_LAB_DIR=lab/scales/n150 .venv/bin/python scripts/run_benchmark.py --cases all --out benchmark_runs_n150.jsonl --lab-dir lab/scales/n150 > logs/benchmark_n150_cloud.log 2>&1 & echo $! > logs/benchmark_n150.pid'
```

- Theo dõi log, `wc -l results/benchmark_runs_n150.jsonl` và tiến độ 40 ca ×6 ô. Không `--no-resume` máy móc trên file đang chạy; raw cuối phải duy nhất, không trùng khóa. Lần final đã kết thúc tự nhiên với 240 dòng; dòng lỗi được giữ, không sửa thành công.
- Nếu gặp sự cố phải dừng: dừng runner, lưu raw hiện tại thành archive riêng có timestamp, không để thành final; destroy lab (`containerlab destroy -t topology.clab.yml --cleanup`), xác nhận `docker ps -aq | wc -l` là `0`, deallocate VM và đóng tunnel. Không dùng raw dở dang cho accuracy.
- Lỗi HTTP 400 `context_length_exceeded` của Nano OneShot N150 là thật do đầu vào vượt 272k token; giữ làm bằng chứng, không đổi model/params giữa chừng hay che bằng accuracy 0%.
- Khi runner tự kết thúc: CSV phải có header +240 dòng; raw đúng **240 dòng = 240 khóa `(case_id, system, model)` duy nhất**, mỗi ô 40 dòng (tính cả dòng lỗi). Chỉ khi đó coi lượt chạy xong; tải raw/CSV/log về và so SHA-256 local–remote trước phân tích.

### 4.5 Tải đủ, kiểm tra hash rồi mới destroy/deallocate

```powershell
$key="$env:USERPROFILE\.ssh\id_ed25519"; $kh=(Join-Path (Get-Location) 'results\cloud_known_hosts')
& scp -i $key -o StrictHostKeyChecking=accept-new -o UserKnownHostsFile="$kh" azureuser@20.24.224.32:~/nt539/results/benchmark_runs_n150.jsonl results/benchmark_runs_n150.jsonl
& scp -i $key -o StrictHostKeyChecking=accept-new -o UserKnownHostsFile="$kh" azureuser@20.24.224.32:~/nt539/results/benchmark_runs_n150.csv results/benchmark_runs_n150.csv
& scp -i $key -o StrictHostKeyChecking=accept-new -o UserKnownHostsFile="$kh" azureuser@20.24.224.32:~/nt539/logs/benchmark_n150_cloud.log results/benchmark_n150_cloud.log
```

Sau khi hash khớp, dọn cloud:

```powershell
& ssh -i $key -o StrictHostKeyChecking=accept-new -o UserKnownHostsFile="$kh" azureuser@20.24.224.32 'cd ~/nt539/lab/scales/n150 && containerlab destroy -t topology.clab.yml --cleanup > ../../../logs/destroy_n150_final.log 2>&1; echo destroy_exit=$?; docker ps -aq | wc -l'
az vm deallocate -g nt539-rca-rg -n nt539-rca-vm
az vm show -d -g nt539-rca-rg -n nt539-rca-vm --query "{name:name,powerState:powerState,publicIps:publicIps}" -o json
```

Kỳ vọng destroy exit 0, **0 container**, SSH exit 0; deallocate exit 0 và `powerState: VM deallocated`. Đóng tunnel job sau khi VM dừng; giữ resource group/ổ đĩa/tài nguyên, không xóa khi chưa có quyết định người dùng. Lượt hiện tại đã thực hiện đủ các kiểm tra này; không cần chạy lại khi chỉ bàn giao. Sau đó, ngày 26-12, quyết định xóa đã được người dùng xác nhận riêng và Mục 7 ghi kết quả; các lệnh trên chỉ dùng lại nếu tái tạo tài nguyên cho một lượt mới.

### 4.6 Validate, phân tích local

```powershell
python scripts/validate_full_dataset.py results/benchmark_runs_n150.jsonl --label 'N150 full 40 cases x 2 models x 3 architectures' --routers 150 --out results/n150_dataset_validation.txt
python scripts/analyze_and_plot.py results/benchmark_runs_n150.jsonl --out-dir results/n150_analysis --label 'Full N150, 40 cases x 2 models x 3 systems' *> results/n150_analysis_run.log
```

- Lượt final đã chạy cả hai lệnh exit 0. Validator ghi `INTEGRITY_OK True`: 240 unique keys, mỗi category 48, 5 ô đủ 40 trả lời, 0 invalid answered prediction, 0 mismatch token/cost/score/metadata ở các lượt trả lời.
- Analyzer vẫn tính all-attempt như đã nêu; `results/n150_analysis/summary_stats.json`, `mcnemar_stats.json`, `verifier_impact.json`, `summary_tables.md` và 5 PNG là sản phẩm tự động. Tài liệu phải luôn tách 40 lỗi API khỏi ước lượng năng lực; `results/n150_error_aware_summary.md` là bản giải thích bổ sung. Không sửa/xóa raw hay dùng mẫu cũ/pilot thay final.

## 5. Artifact cuối và toàn vẹn dữ liệu

| File | Byte | SHA-256 / ghi chú |
|---|---:|---|
| `results/benchmark_runs_n150.jsonl` | 1.487.019 | `6400ccdcc170a5438bbe2c782a5317bc35cdd30fe2b8751ab42905ecd81c8fb0` — remote khớp |
| `results/benchmark_runs_n150.csv` | 52.330 | `eb6fb43258da9a15d035e3979026535847371e43f8fe117c8369293bc6ea7638` — remote khớp |
| `results/benchmark_n150_cloud.log` | 44.290 | `9d1520d3294e3199307d515de650dd64bf88a18e78e572d9e2d9dd00989f62f2` — remote khớp; 324 dòng, kết thúc lưu thành công |
| `results/deploy_n150_cloud.log` | 78.665 | `c8c683c7dea4d9a868a6a3c45b6a393139a7928d4cead635e30b282468b62d00` — hash local của bản đã tải |
| `results/destroy_n150_cloud.log` | 9.321 | `c0ba896cee0857baacced874da5ae3bdd7b689230ccb94e5352658dc5a18e4ef` — remote khớp |
| `results/verify_faults_n150_full_cloud.log` | 2.525 | `d5a378c866140f54edeeabd65d129e529d70d02ebeffd510665b66a8afa66719` — 40/40 PASS, 152 container |
| `results/benchmark_runs_n150_interrupted_quota.jsonl` | 202.886 | `46c8171276ceaa01ba7bf89a86fb493204c42bd2ee02c14069da024171bda954` — lịch sử, khóa riêng |
| `results/benchmark_n150_cloud_interrupted_quota.log` | 16.011 | `39b69c2d2ea0925d50e867168cf2a1f5ab5895690468ff8f5d38fa9cacf7ab86` — lịch sử, khóa riêng |
| `results/benchmark_runs.jsonl` (baseline) | 1.519.079 | `9650f9d6b7d55ced08b1c7fe5e67cace3276bb43afd0d72b22cc81a569c4c5fc` — không sửa |
| `results/benchmark_runs_n10.jsonl` | 1.529.111 | `9a7d81f59c1bf76a9384c34638b475dff55ec0181cd4fee5fff9310fffa415b2` — không sửa |
| `results/benchmark_runs_n70.jsonl` | 1.544.461 | `519249899552ff286f55bfbf0a2746fbed67506918dd408858084f0c91e1f5d7` — không sửa |
| `results/benchmark_runs_n70.csv` | 41.521 | `b945a34e270caa67a717528c15183a36fd36ae05ee50f9101700ee6f8d1e3545` — không sửa |

- `results/n150_dataset_validation.txt` ghi kích thước/hash raw khớp, `240 rows`, `240 unique_keys`, `40 cases`, category 48 mỗi loại, 200 answered/40 nonempty errors, `INTEGRITY_OK True`; không có lỗi 403.
- `results/n150_analysis/` giữ `summary_stats.json`, `mcnemar_stats.json`, `verifier_impact.json`, `summary_tables.md` và 5 biểu đồ PNG. Các phân tích N10/N70/N150 pilot cũ vẫn tách thư mục riêng.
- `results/n150_error_aware_summary.md` là diễn giải cuối: bảng chính đặt N/A cho ô không có câu trả lời, ghi rõ quy ước all-attempt của analyzer và phân biệt $6,543384 (tổng trường raw) với quota proxy $5,8656 daily đã dùng.
- Không commit/push; các tệp dirty từ trước gồm `PROGRESS_SLIDES_NT539_D3.html/.pdf`, `src/lab_exec.py` và nhiều tệp tracked khác vẫn được giữ nguyên, không revert mù. README, báo cáo, slides và runbook này được cập nhật riêng.

## 6. Hoàn tất bản PDF cuối và QA trình bày (2026-12-26)

Đợt rà PDF trước khi phát hành phát hiện bốn điểm cần sửa trong nguồn HTML: abstract chỉ nêu baseline; tiêu đề/dẫn nhập Mục 4 chưa nói rõ là baseline 6 router; khối lệnh Mục 7 bị cắt ngang bên phải vì `overflow-x: auto`; tiêu đề Phụ lục F trên slide 19 xuống dòng lẻ "API". Đã sửa trực tiếp nguồn:

- Abstract báo cáo ghi rõ phạm vi baseline Mục 1–7 giữ nguyên, đồng thời nêu kết quả cuối N150 Mục 8.7: 240 dòng thô, 200 câu trả lời, 40 lỗi HTTP 400 đầu vào của Nano One-Shot do vượt trần 272.000 token; các ô đó là N/A, không phải 0%. Các ô đo được Gemini Strict Joint 47,5% > Single 37,5% > Multi 35,0%; Nano Single 15,0% > Multi 12,5%, One-Shot N/A. Nêu giới hạn một lần chạy 40 ca cố định, McNemar cặp Single–Multi p=1,0 và không diễn giải N70–N150 như suy giảm năng lực.
- Tiêu đề và dẫn nhập Mục 4 ghi rõ là kết quả baseline 6 router; kết quả mở rộng/N150 nằm ở Mục 8.
- CSS `pre` chuyển sang `white-space: pre-wrap; overflow-wrap: anywhere; overflow-x: visible`, giữ nguyên nội dung lệnh và tránh cắt ngang khi in.
- Tiêu đề slide 19 rút gọn còn “Phụ lục F · Kết quả N150: 240 dòng thô, 200 trả lời, 40 lỗi API”, đủ một dòng, không đổi số liệu hay nội dung cảnh báo.

Render headless Chrome qua Playwright, in từ chính nguồn HTML sau chỉnh sửa, ghi đè trực tiếp hai tệp PDF chuẩn:

| Tệp | Byte | SHA-256 | Kiểm hình thức |
|---|---:|---|---|
| `REPORT_NT539_D3.html` | 90.169 | `b4b25b086488f092c49a15809df825d46fac11addc7caee2e35d63e304f96527` | nguồn báo cáo cuối sau xóa Azure |
| `REPORT_NT539_D3.pdf` | 1.167.064 | `2b96ece10bab783665402ab142658827bd2fc1e1caf06f7d5adaf33070483b27` | 14 trang A4, mỗi trang 594,96 × 841,92 pt |
| `SLIDES_NT539_D3.html` | 37.391 | `9362e614e9e28bdfd492c3ed5733b6e1b632858320262b08124464cba26a4627` | nguồn slide cuối sau xóa Azure |
| `SLIDES_NT539_D3.pdf` | 806.976 | `6669ee6bb7f332979a703885b64ba7b40f9cf2430d215fec401f50e4a938b411` | 20 trang 960 × 540 pt |

QA cuối:

- Kiểm tra ảnh raster các trang bị ảnh hưởng và toàn bộ 20 slide: abstract vừa trang 1, tiêu đề Mục 4 đúng phạm vi, khối lệnh Mục 7 xuống dòng trong khung không còn cắt; slide 19 vừa một dòng, bảng/cảnh báo và chân trang 6/7 không chồng lấp; các phụ lục A–G hiển thị đủ. Báo cáo giữ 14 trang, không tăng trang hay tràn lề; không có trang trắng mới.
- So khớp điểm ảnh qua hai đợt rà: đợt đầu trùng 14/14 trang báo cáo và 20/20 slide với candidate đã xem, chỉ các trang sửa đổi thay đổi điểm ảnh (báo cáo trang 1, 3, 8–13; slide 19). Đợt hai sau khi cập nhật trạng thái xóa Azure chỉ thay đổi **trang 13 báo cáo** và **trang 20 slide**; đã raster hóa và xem trực tiếp cả hai trang: Mục 8.7 nêu `az group delete --yes` exit 0 và `az group exists` false; Mục 8.8 không còn câu giữ tài nguyên; khung Phụ lục G xuống dòng gọn trong khung, không đè ghi chú lưu trữ hay chân trang 7/7. Tổng số trang cuối vẫn 14 và 20.
- Trích xuất văn bản từ PDF chuẩn bằng PyMuPDF và quét các mẫu trạng thái cũ/khả nghi (`đang chờ`, `chờ chạy`, `chưa chạy`, `chưa hoàn tất`, `sẽ chạy/cập nhật/bổ sung/triển khai`, `còn chờ`, `TBD`, `TODO`, `placeholder`, `chưa có kết quả`): không ghi nhận mẫu nào. Các ngữ cảnh "0%" còn xuất hiện thuộc pilot lịch sử n=5/N10 riêng hoặc câu giải thích lỗi API không phải accuracy 0%; bảng chính dùng N/A. Báo cáo không còn liên kết neo nội bộ gãy; chân trang phụ lục hiển thị đúng 1/7 đến 7/7. Bản PDF sau xóa Azure không còn câu “không xóa ổ đĩa/tài nguyên” hay “giữ VM/ổ đĩa/resource group và toàn bộ bằng chứng”; đã kiểm chứng bằng tìm chuỗi bỏ khoảng trắng.
- Hai tài liệu hướng dẫn tại thời điểm QA đó: `README.md` 36.098 byte, SHA-256 `bba75af5d6ced9264df5a6b2c64477da070962797a5c53b984431f282abaa7a5`; `results/n150_error_aware_summary.md` 5.128 byte, SHA-256 `dcf06db82f1297fa0f025437878f1b818ed7f1b30e98065bbc3a122c8034cd35` (không đổi). Hash README là ảnh chụp lịch sử trước khi bổ sung ghi nhận xác minh lại Azure ở Mục 8; nội dung mới không thay đổi số liệu benchmark hay tài liệu PDF.

## 7. Xóa toàn bộ resource group Azure sau bàn giao (2026-12-26)

- Sau khi báo cáo, slide và runbook đã chốt, người dùng hỏi có thể xóa tài nguyên Azure không. Đã kiểm tra chỉ đọc: resource group `nt539-rca-rg` còn tồn tại, VM `nt539-rca-vm` ở trạng thái `VM deallocated`, cùng ổ đĩa OS `nt539-rca-vm_OsDisk_1_bc7bab68fd9e4b92b704fe97abac2f9f`, NIC `nt539-rca-vmVMNic`, NSG `nt539-rca-vmNSG`, public IP `nt539-rca-vmPublicIP` và VNet `nt539-rca-vmVNET`.
- Đã hỏi rõ phạm vi và người dùng chọn **xóa toàn bộ `nt539-rca-rg`**. Thực hiện `az group delete --name nt539-rca-rg --yes --only-show-errors`: exit 0. Kiểm tra lại: `az group exists --name nt539-rca-rg` trả về **false**; danh sách resource group còn `NetworkWatcherRG` và `rg-dsh-standby`, không bị đụng tới.
- Hậu quả: VM, ổ đĩa, NIC, NSG, IP công khai và VNet của lab đã bị xóa; không còn tài nguyên benchmark nào trong nhóm này để thuê bao. Thao tác không thể khôi phục từ Azure, nhưng không ảnh hưởng tới dữ liệu local: raw/CSV/log/validation/phân tích, tệp nguồn, ảnh và báo cáo đã lưu vẫn còn nguyên. Không có commit/push nào được thực hiện.
- Trạng thái xóa Azure hiện hành đã được cập nhật vào `README.md` (trạng thái mở rộng và Mục 3.2), `REPORT_NT539_D3.html/.pdf` (Mục 8.7–8.8), `SLIDES_NT539_D3.html/.pdf` (Phụ lục G) và Mục 2/Mục 7 của runbook này. Các câu ghi “đã giữ lại” trước đây là trạng thái lịch sử lúc kết thúc benchmark, không phải trạng thái Azure hiện tại.

## 8. Xác minh lại 11/11 kiểm thử trên Azure và dọn sạch lần hai (2026-12-26 UTC)

- **Mục đích:** sau lần bàn giao, chạy `unittest` trên máy local chỉ đạt 9/11 vì N10/WSL không hoạt động và Azure đã bị xóa. Hai kiểm thử `test_oneshot_collect_full_dump` và `test_tools_and_lab_health` cần lab thật. Người dùng yêu cầu tái tạo lab trên Azure để hoàn tất hai kiểm thử này và xóa Azure ngay khi làm xong. Không chạy lại benchmark, không gọi LLM, không thay đổi raw/CSV/phân tích/báo cáo.
- **Hạ tầng tạm:** tạo mới resource group `nt539-rca-rg` tại `eastasia`, VM `nt539-rca-vm`, `Standard_B4ms` (quan sát 4 vCPU, 15.983 MiB RAM), Ubuntu 24.04.5 LTS, ổ 29 GiB. Khóa SSH local hiện có, không ghi khóa/token vào repo hay log. Mở SSH rồi cài Docker Engine `29.10.2`, Containerlab `0.83.0` (cùng phiên bản với các lượt trước), clone repo công khai tại đúng commit `5cad957f35fa5f5ebd6bf5f3439eb9211e24d679`, tạo lại ảnh `nt539-frr:10.3.1` từ `lab/Dockerfile` và cài `requirements.txt` trong `.venv` Python `3.12.3`.
- **Deploy và health:** `containerlab deploy -t topology.clab.yml --reconfigure` trả về `DEPLOY_EXIT=0`; đúng **12 container đang chạy** (R1–R10, H1, H2). `lab_health_check(wait_sec=120, check_primary_path=True)` trả về `True`; ping H1 → H2 và HTTP tới `10.2.2.20:80` đều exit 0; traceroute 5 chặng: `10.1.1.1`, `10.12.0.2`, `10.24.0.2`, `10.46.0.2`, `10.2.2.20`. Đây là đường đi chính của N10, không phải kết quả benchmark mới.
- **Kiểm thử tích hợp riêng:** chạy `.venv/bin/python -m unittest -v tests.test_project.TestProjectSuite.test_oneshot_collect_full_dump tests.test_project.TestProjectSuite.test_tools_and_lab_health` trên VM: cả hai **ok**, `Ran 2 tests in 2.941s — OK`; mã thoát 0. Log local `results/targeted_integration_n10_azure_reverify.log`, 302 byte, SHA-256 `e833d7d568c334a56ef7615bd129de671fa5309da24936f52e4d473a4eda88c8`.
- **Toàn bộ bộ kiểm thử:** chạy `.venv/bin/python -m unittest discover -s tests -v` trên cùng VM và lab: **11/11 ok**, `Ran 11 tests in 3.864s — OK`; mã thoát 0. Sau kiểm thử vẫn đủ **12 container**. Log local `results/unittest_full_n10_azure_reverify.log`, 1.766 byte, SHA-256 `2524fc7d64c693f90b5475221f173667005ddff3391abadecac30185a3482e26`. Đây là lần chạy mới trên Azure ngày 2026-12-26 UTC, không phải log lịch sử ngày 2026-12-25.
- **Log triển khai:** tải về `results/deploy_n10_azure_reverify.log`, 8.093 byte, SHA-256 `c7b11723464335ef7c6b3af5edbd5fa42d50e33807bbe23c78caaf44f8687cf8`. Cả ba SHA-256 đã đối chiếu khớp với `sha256sum` trên VM trước khi xóa.
- **Dọn Azure:** lệnh `az group delete --name nt539-rca-rg --yes --only-show-errors` bắt đầu lúc `2026-12-26T10:25:27Z`, kết thúc lúc `2026-12-26T10:28:37Z`, exit 0. Kiểm tra lại lúc `2026-12-26T10:29:20Z`: `TARGET_RG_EXISTS=false`; resource group còn lại chỉ là `NetworkWatcherRG` và `rg-dsh-standby` (cùng VM standby `vm-dsh-standby`, không thuộc lab và không bị đụng tới). VM tạm, đĩa, NIC, NSG, IP công khai đều bị xóa theo resource group; không còn tunnel hay tiến trình từ xa nào được giữ lại.
- **Ý nghĩa:** 11/11 xác nhận mã nguồn tại commit `5cad957` vượt qua cả hai kiểm thử tích hợp trên môi trường lab N10 thật được dựng lại sạch, đồng thời toàn bộ kiểm thử phân tích/hợp đồng dữ liệu tiếp tục đạt. Đây là bằng chứng kiểm thử phần mềm; không thay đổi các kết quả nghiên cứu đã công bố. Sau khi xóa Azure, muốn chạy lại hai kiểm thử phụ thuộc lab phải dựng lab Containerlab hoạt động trở lại; trạng thái local không có lab vẫn là giới hạn môi trường, không phải thất bại mới của mã. Biên bản tổng hợp: `results/n10_azure_reverification.md`.
