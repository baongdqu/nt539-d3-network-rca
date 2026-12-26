# Xác minh lại hai kiểm thử tích hợp trên lab N10 Azure

Ngày xác minh: **2026-12-26 (UTC)**. Mã nguồn: commit `5cad957f35fa5f5ebd6bf5f3439eb9211e24d679`. Mục đích: khẳng định lại hai kiểm thử cần lab đang chạy (`test_oneshot_collect_full_dump`, `test_tools_and_lab_health`) sau khi môi trường local/WSL và Azure cũ đã ngừng hoạt động. Đây là kiểm thử phần mềm, không chạy lại benchmark và không sửa bất kỳ kết quả nghiên cứu nào.

## Môi trường tạm

| Thành phần | Ghi nhận |
|---|---|
| Azure | Resource group `nt539-rca-rg`, VM `nt539-rca-vm`, vùng `eastasia`, `Standard_B4ms`, Ubuntu 24.04.5 LTS |
| Tài nguyên quan sát | 4 vCPU, 15.983 MiB RAM, ổ hệ điều hành 29 GiB |
| Mã nguồn | Clone công khai từ GitHub, checkout đúng commit `5cad957f35fa5f5ebd6bf5f3439eb9211e24d679` |
| Container runtime | Docker Engine `29.10.2` |
| Lab | Containerlab `0.83.0`, ảnh `nt539-frr:10.3.1` build lại từ `lab/Dockerfile`, 12 container R1–R10, H1, H2 |
| Python | `3.12.3`; cài `requirements.txt` trong `.venv` trên VM |

## Triển khai và sức khỏe lab

- `containerlab deploy -t topology.clab.yml --reconfigure`: `DEPLOY_EXIT=0`; `RUNNING_CONTAINERS=12`, `ALL_CONTAINERS=12`.
- `lab_health_check(wait_sec=120, check_primary_path=True)`: `True`.
- Ping H1 → H2 exit 0; HTTP tới `10.2.2.20:80` exit 0.
- Traceroute H1 → H2 ghi nhận đủ 5 chặng: `10.1.1.1`, `10.12.0.2`, `10.24.0.2`, `10.46.0.2`, `10.2.2.20`.

## Kết quả kiểm thử

### Hai kiểm thử tích hợp cần lab

```text
test_oneshot_collect_full_dump (tests.test_project.TestProjectSuite.test_oneshot_collect_full_dump) ... ok
test_tools_and_lab_health (tests.test_project.TestProjectSuite.test_tools_and_lab_health) ... ok

----------------------------------------------------------------------
Ran 2 tests in 2.941s

OK
```

Mã thoát: `0`. Log gốc: `results/targeted_integration_n10_azure_reverify.log`.

### Toàn bộ bộ kiểm thử

```text
Ran 11 tests in 3.864s

OK
```

Mã thoát: `0`. Tất cả 11 kiểm thử đều báo `ok`; sau khi chạy vẫn còn đủ 12 container. Log gốc: `results/unittest_full_n10_azure_reverify.log`.

## Bằng chứng và toàn vẹn

| Tệp local | Byte | SHA-256 |
|---|---:|---|
| `results/targeted_integration_n10_azure_reverify.log` | 302 | `e833d7d568c334a56ef7615bd129de671fa5309da24936f52e4d473a4eda88c8` |
| `results/unittest_full_n10_azure_reverify.log` | 1766 | `2524fc7d64c693f90b5475221f173667005ddff3391abadecac30185a3482e26` |
| `results/deploy_n10_azure_reverify.log` | 8093 | `c7b11723464335ef7c6b3af5edbd5fa42d50e33807bbe23c78caaf44f8687cf8` |

Ba hash trên được tính lại từ tệp đã tải về và khớp `sha256sum` của bản gốc trên VM trước khi xóa Azure. Các log nằm trong `results/` đã được đưa vào Git một cách chủ đích dù `.gitignore` bỏ qua `*.log`.

## Dọn dẹp Azure

- Bắt đầu `az group delete --name nt539-rca-rg --yes --only-show-errors`: `2026-12-26T10:25:27Z`.
- Kết thúc với mã thoát `0`: `2026-12-26T10:28:37Z`.
- Kiểm tra lại lúc `2026-12-26T10:29:20Z`: `az group exists --name nt539-rca-rg` trả về `false`.
- Các resource group còn lại: `NetworkWatcherRG`, `rg-dsh-standby`. Các tài nguyên và VM `vm-dsh-standby` của nhóm standby không bị đụng tới.
- Không có tài nguyên, tunnel hay tiến trình từ xa nào của lab N10 tạm được giữ lại.

## Diễn giải

Kết quả **11/11 OK** áp dụng cho lần chạy trên Azure với lab N10 thật đang hoạt động, dựng sạch từ đúng mã nguồn đã công bố. Điều này xác nhận hai kiểm thử trước đây thất bại trên máy local do thiếu lab, không phải lỗi mã nguồn. Các kết quả benchmark, phân tích và kết luận nghiên cứu đã công bố không thay đổi. Sau khi xóa Azure, việc chạy lại hai kiểm thử phụ thuộc lab vẫn cần một lab Containerlab đang hoạt động.
