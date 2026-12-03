# Team

LAB 19 · Dataset từ environment của bạn. Nhóm 1–3 người · 105 phút trong buổi · nộp 12:45–13:00.

Hai phần: **environment** (task + verifier) và **dataset** (sinh → chấm → lọc). Nộp ba thứ: code, dataset, README một trang. Cách chấm: [RUBRIC.md](RUBRIC.md).

## Thông tin nhóm

- Tên nhóm (`TenNhom`, không dấu, không khoảng trắng): `NguyenHuyGiang`
- Lớp: `L3A`
- Nơi nộp (repo, notebook hoặc thư mục; hình thức tự do, miễn người khác mở ra và hiểu được): Repo hiện tại (`K5-L3A-Track3-DAY19-NguyenHuyGiang-2A202603543-SyntheticDatasetLab`)
- Task nhóm chọn: Sinh hàm Python 3 (stdlib only) vượt qua bộ public + hidden unit tests với verifier 4 lớp

## Thành viên

Họ tên đầy đủ và MSSV của mọi thành viên. Nhóm một người chỉ điền dòng 1; nhóm hai người để trống dòng 3.

| STT | Họ và tên | MSSV | Vai |
| --: | --------- | ---- | --- |
|   1 | Nguyễn Huy Giang | 2A202603543 | Environment, Verifier, Red-team, Dataset & README (làm cá nhân) |
|   2 |           |      |     |
|   3 |           |      |     |

## Cá nhân

## NguyenHuyGiang-2A202603543

### Phần việc phụ trách

Phụ trách toàn bộ cả Phần 1 (Environment + Verifier + Red-team) và Phần 2 (Sinh + Chấm + Lọc + Thống kê + README) tại:
- [`src/tasks.py`](src/tasks.py)
- [`src/env.py`](src/env.py)
- [`src/verifier.py`](src/verifier.py)
- [`src/test_verifier.py`](src/test_verifier.py)
- [`src/generate.py`](src/generate.py)
- [`src/stats.py`](src/stats.py)
- [`data/raw_rollouts.jsonl`](data/raw_rollouts.jsonl), [`data/dataset_kept.jsonl`](data/dataset_kept.jsonl), [`data/dataset_dpo_pairs.jsonl`](data/dataset_dpo_pairs.jsonl), [`data/dataset_rejected.jsonl`](data/dataset_rejected.jsonl)

### Đóng góp cụ thể

- **Task & Environment:** Xây dựng 20 task thuật toán/parsing/state-machine có lời giải tham chiếu (`seed=0..19`) với giao diện `CodeEnv` (`reset(seed)`, `actions`, `step`, `verify`).
- **Verifier 4 lớp (`verify_v2`):** (1) Tách code từ block ```` ```python ... ``` ````; (2) kiểm tra AST (1 hàm đúng tên, chặn `os`, `sys`, `eval`, `exec`, `open`, `ast`, …); (3) chạy `public_tests` + `hidden_tests` trong subprocess `python -I` có `timeout=2.0s` và `deepcopy` tham số; (4) so sánh nghiêm ngặt kiểu dữ liệu (`strict_equal`).
- **Ca đã thử lừa (`src/test_verifier.py`):** So sánh `verify_v1` (chỉ chạy `public_tests` với `==`) và `verify_v2` trên 6 ca: hardcode ví dụ công khai, giả mạo kiểu (`1`/`0` thay `True`/`False`), lách bằng `eval()`, side-effect `import os`, vòng lặp vô hạn (`timeout`), output rỗng / `print()`. Ca 1–4 lọt qua `v1` nhưng đều bị `v2` chặn (`6/6` ca đạt).
- **Dataset (`qwen2.5:3b` trên Ollama local, `temp=0.8`, `k=4`):** Sinh `80` lượt trên `20` task; giữ `4` mẫu PASS sau AST dedupe (`5.00%`), tạo `10` cặp DPO từ `3` task có cả PASS và FAIL, loại `76` mẫu kèm lý do (`wrong_answer`: 56, `runtime_error`: 16, `forbidden_ast`: 2, `timeout`: 1, `syntax_error`: 1).
- **AI coding assistant:** Có sử dụng AI coding assistant để hỗ trợ viết code, test red-team và soạn báo cáo; đã chạy kiểm chứng lại toàn bộ bằng lệnh trên máy.

### Bằng chứng

- Kiểm tra 20/20 lời giải tham chiếu và 6/6 ca red-team: `python src/test_verifier.py`
- Kiểm tra và tái chấm toàn bộ số liệu dataset (80/80 khớp 100%): `python src/stats.py --reverify`
- Lưu ý tình trạng chưa làm: Chưa kiểm tra độ phức tạp thời gian lớn ngoài ngưỡng `2.0s` và chưa fine-tune thử model trên dataset thu được (lab dừng ở khâu dataset).
