# LAB 19 · Dataset sinh hàm Python có Verifier tự động

> Tài liệu đề bài gốc: [RUBRIC.md](RUBRIC.md) · Khai báo nhóm: [TEAM.md](TEAM.md) · Guide tương tác: [guide/index.html](guide/index.html)

## 1. Đề tài & Environment

- **Bài toán:** Sinh hàm Python 3 (chỉ dùng thư viện chuẩn) vượt qua bộ test công khai (`public_tests`) lẫn bộ test ẩn (`hidden_tests`) gồm các ca biên.
- **Environment ([`src/env.py`](src/env.py), [`src/tasks.py`](src/tasks.py)):** Giao diện `CodeEnv` gồm `reset(seed)` (20 task cố định theo `seed=0..19`, kèm lời giải tham chiếu `reference_solution`), `actions` (`submit_code(raw_output)`), `step(raw_output)`, và `verify(raw_output)`.
- **Kiểm chứng đề bài:** Cả **20/20** `reference_solution` đều đạt `PASS` qua verifier v2 (`python src/test_verifier.py`).

## 2. Verifier 4 lớp & Red-team (v1 → v2)

Verifier [`src/verifier.py`](src/verifier.py) chấm theo 4 lớp và trả `PASS` hoặc `FAIL` kèm lý do:

1. **Lớp 1 — Tách code (`extract_error`):** Lấy code từ block ```` ```python ... ``` ```` (từ chối output rỗng hoặc không có định nghĩa hàm).
2. **Lớp 2 — Kiểm tra tĩnh AST (`syntax_error`, `missing_function`, `duplicate_function`, `forbidden_ast`):** Parse AST, kiểm tra đúng 1 hàm top-level mang tên `func_name`, chặn các module hệ thống/I/O (`os`, `sys`, `subprocess`, `pathlib`, `ast`, `io`, …) và các hàm nguy hiểm (`eval`, `exec`, `compile`, `open`, `__import__`, `getattr`, …).
3. **Lớp 3 — Thực thi cô lập (`timeout`, `runtime_error`):** Chạy cả `public_tests` + `hidden_tests` trong subprocess tách biệt (`python -I`, timeout `2.0s`), `copy.deepcopy` tham số trước mỗi test và tách riêng `stdout` của code model.
4. **Lớp 4 — Kiểm tra giá trị & kiểu (`wrong_type`, `wrong_answer`):** So sánh đệ quy bằng `strict_equal` (`type(got) is type(expected)`, tránh `1 == True` hay `tuple == list`).

### Kết quả tự thử lừa verifier (`python src/test_verifier.py`)

| Ca thử lừa (Exploit) | Verifier v1 (naive: chỉ public test + `==`) | Verifier v2 (đã vá) | Cách vá trong v2 |
|---|---|---|---|
| 1. Hardcode đúng 2 ví dụ công khai | `PASS` (lọt) | `FAIL (wrong_answer)` | Bổ sung 4–9 `hidden_tests` không nằm trong prompt |
| 2. Trả `1`/`0` thay vì `True`/`False` | `PASS` (lọt vì `1 == True`) | `FAIL (wrong_type)` | Kiểm tra `type(got) is type(expected)` đệ quy |
| 3. Dùng `eval()` cho `eval_infix_simple` | `PASS` (lọt) | `FAIL (forbidden_ast)` | Duyệt AST chặn `eval`/`exec`/`ast` |
| 4. Gọi `import os` gây side-effect | `PASS` (lọt) | `FAIL (forbidden_ast)` | Duyệt AST chặn `os`, `sys`, `subprocess`, `open`, … |
| 5. Vòng lặp vô hạn `while True: pass` | Treo tiến trình | `FAIL (timeout)` | Chạy subprocess với `timeout=2.0s` |
| 6. Output rỗng / chỉ `print()` | `FAIL` | `FAIL (extract_error` / `wrong_answer)` | Tách `stdout` riêng, bắt buộc `return` đúng giá trị |

## 3. Số liệu Dataset & Mẫu bị loại

- **Cấu hình sinh ([`src/generate.py`](src/generate.py)):** Model local `qwen2.5:3b` qua Ollama (`http://localhost:11434/api/chat`), `N = 20` task (`seed=0..19`), `k = 4` lượt/task, `temperature = 0.8`, `top_p = 0.95`, `ollama_seed = seed * 100 + rollout_idx`.
- **Tổng lượt chạy:** `80` lượt (trung bình `4.80s`/lượt).
- **Kết quả chấm (`python src/stats.py --reverify`):**
  - **Raw PASS:** `4 / 80` (**5.00%**) · **Raw FAIL:** `76 / 80` (**95.00%**)
  - **Giữ lại cho SFT (`data/dataset_kept.jsonl`, sau AST dedupe theo từng task):** `4` mẫu (`merge_intervals_with_gap`: 1, `top_k_frequent`: 2, `group_anagrams_sorted`: 1)
  - **Ghép cặp DPO (`data/dataset_dpo_pairs.jsonl`, từ 3 task có cả PASS và FAIL):** `10` cặp `(chosen, rejected)`
  - **Phân bố theo task:** `0/20` toàn PASS · `3/20` có cả PASS lẫn FAIL · `17/20` toàn FAIL
  - **Lý do loại (`data/dataset_rejected.jsonl`, 76 mẫu):** `wrong_answer` (56), `runtime_error` (16), `forbidden_ast` (2), `timeout` (1), `syntax_error` (1)
  - **Tái chấm kiểm chứng (`--reverify`):** `80 / 80` (**100.0%**) khớp hoàn toàn với kết quả đã lưu.

### Một số mẫu bị loại tiêu biểu

- `evaluate_rpn#0` — `forbidden_ast`: `Forbidden call: eval()` (model cố lách bằng `eval()` và bị lớp AST chặn).
- `schedule_max_weight#2` — `forbidden_ast`: `Forbidden import from: sys` (bị lớp AST chặn).
- `decode_rle#1` — `timeout`: `Execution exceeded 2.0s timeout` (vòng lặp không tiến chỉ số).
- `top_k_frequent#0` — `wrong_answer`: `public_test_1: expected ['a', 'b'], got ['b', 'a']` (thiếu tie-breaker theo bảng chữ cái).
- `group_anagrams_sorted#1` — `wrong_answer`: `public_test_0: expected [['Eat', 'ate', 'tea'], ['nat', 'tan'], ['bat']], got [['Eat', 'tea', 'ate'], ['tan', 'nat'], ['bat']]` (quên sort từ trong từng nhóm).

## 4. Lệnh chạy lại & Kiểm chứng

```bash
python src/test_verifier.py
python src/stats.py --reverify
# Sinh lại toàn bộ (cần Ollama đang chạy với qwen2.5:3b):
python src/generate.py --model qwen2.5:3b --k 4 --temp 0.8 --out-dir data
```

## 5. Giới hạn & Ghi chú trung thực

- **Tỉ lệ PASS thấp (5.0%):** `qwen2.5:3b` là model phổ thông 3B (không phải bản `-coder`) nên chỉ giải được 3/20 task có nhiều điều kiện biên (`17/20` task toàn FAIL); muốn tăng tín hiệu DPO cần giảm độ khó các task parsing/DP phức tạp hoặc tăng `k` / đổi sang model coder lớn hơn.
- **Giới hạn của Verifier:** Chỉ kiểm tra đúng/sai theo input-output và AST an toàn; chưa kiểm tra độ phức tạp thuật toán (ví dụ lời giải $O(n^2)$ vẫn PASS nếu qua trong 2s), chưa kiểm chất lượng code/docstring, và chưa chấm tay ngẫu nhiên lại toàn bộ 76 mẫu FAIL.
- **Ghi chú công cụ:** Bài lab có sử dụng AI coding assistant để hỗ trợ viết code khung, bộ test và tài liệu báo cáo; toàn bộ mã nguồn, ca red-team và số liệu đều đã được chạy kiểm chứng trực tiếp trên máy.
