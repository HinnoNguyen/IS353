# Sự cố lộ test2 trước khi khóa pipeline

Ghi ngày 12/12/2026 (Bằng). Mọi mốc giờ theo giờ Việt Nam (+07). Các lệnh kiểm tra ở mục 3 chạy lại được trên repo.

## 1. Diễn biến

| Thời điểm | Sự việc |
|---|---|
| 23/11 20:37 | Lần sửa cuối cùng vào code pipeline: commit `83ba59b` (T32, Ân: sửa lỗi Country → Tag của (B)) |
| 24/11 14:11 | Commit `b4f5fe9` thêm `DoAn/private/test2_BaoOnly.zip` lên nhánh `huong/test2-nhap` |
| 24/11 14:12 | Mở PR #21 "KHÔNG MERGE – T58 (Hương): bản nháp test2 gửi Bảo duyệt". Repo `HinnoNguyen/IS353` ở chế độ **công khai** |
| 03/12 | Phát hiện sự cố (theo kế hoạch cuối kỳ của Bảo, 09/12) |
| 12/12 19:38 | Tạo tag `freeze-cuoi-ky` trên `main` (`253b7ef`) |
| 12/12 19:39 | Đóng PR #21 và xóa nhánh `huong/test2-nhap` |
| 12/12 | Công bố test2 lên `main` kèm mã băm (PR công bố test2) |

## 2. Nội dung bị lộ

File `test2_BaoOnly.zip`, 31.414 byte, **không đặt mật khẩu**, sha256 `20bd155fe6ec70df236dae3fe8c4f56c6d6323fe9661321a5dcb33542893d723`. Trong đó có:

- `test2/test2.json`: 175 câu hỏi **kèm gold**;
- `test2/templates/*.json`: 25 template;
- `test2/build_test2.py`: script sinh bộ câu hỏi;
- `test2/build_report.md`, `test2/bao_cao_test2.md`: báo cáo của Hương.

Bản test2 được công bố chính là bản trong file zip này, không sửa gì (mục 4).

## 3. Bằng chứng code pipeline không đổi sau khi lộ

Code pipeline gồm: `eval/baselines/`, `eval/proposed/`, `eval/pilot_text2cypher.py`, `eval/run_eval.py`, `eval/llm.py`,
`eval/split_dev_test.py` (sinh Cypher, sửa lỗi, chạy và chấm).

1. Không có commit nào trên `main` sửa code pipeline sau thời điểm lộ. Lệnh sau chạy ngày 12/12 cho kết quả **rỗng**:

   ```bash
   git log --since="2026-11-24 14:11" --oneline origin/main -- DoAn/eval/baselines DoAn/eval/proposed \
       DoAn/eval/pilot_text2cypher.py DoAn/eval/run_eval.py DoAn/eval/llm.py DoAn/eval/split_dev_test.py
   ```

   Lệnh tương tự cho cả thư mục `DoAn/eval` cũng ra rỗng. Từ 24/11 14:11 đến lúc tạo tag, `main` chỉ có thêm PR #22 (Khôi): kết quả `proposed_ab` trên dev và bảng tiến độ, không chạm vào `eval/`.

2. Code pipeline ở tag giống hệt commit `83ba59b`. Lệnh sau ra **rỗng**:

   ```bash
   git diff --stat 83ba59b freeze-cuoi-ky -- DoAn/eval/baselines DoAn/eval/proposed DoAn/eval/pilot_text2cypher.py \
       DoAn/eval/run_eval.py DoAn/eval/llm.py DoAn/eval/split_dev_test.py
   ```

3. Tag `freeze-cuoi-ky`:
   - trỏ vào commit `253b7efb23ad61f2100ba415c074d23e7d1703a4` (merge PR #22, 03/12);
   - người tạo: Bang3107, 12/12/2026 19:38;
   - lời nhắn: "Khoa pipeline cuoi ky: code sinh Cypher va ham cham khong doi tu 23/11 (83ba59b)".

   Tag được tạo muộn hơn mốc 22/11 trong kế hoạch, nhưng code được khóa vẫn là code ngày 23/11, trước thời điểm lộ.

Trước khi tạo tag đã có các bước kiểm tra sau:

- `pytest`: 85 đạt, 2 xfail (cố ý).
- oracle: dev 92/92, `dev_zero` 20/20.
- Chạy thử 3 câu dev (`--limit 3 --interleave`, cache riêng `--run 9`) cho cả 10 cấu hình: B0, B1, B2, `proposed_a`, `proposed_ab`, `proposed_abc`, `proposed`, `proposed_no_a` trên gpt-oss-20b, B3 và `proposed` trên gpt-oss-120b. Không có `llm_error` hay traceback, nên không phải sửa code nào.

## 4. Biện pháp

1. **Khóa pipeline** bằng tag ở trên. Từ đây không sửa các đường dẫn ở mục 3.
2. **Gỡ nhánh lộ:** đóng PR #21, xóa nhánh `huong/test2-nhap`. Hạn chế: GitHub vẫn giữ commit `b4f5fe9` trong trang PR #21 đã đóng. Sau khi test2 được công bố, việc này không còn ảnh hưởng.
3. **Công bố test2 kèm mã băm.** Mã băm của `eval/questions/test2.json`, tính bằng `canonical_hash`:
   - giá trị `46780d6aabb01eddbd4d9666385097d3ca6b5ffff89429659f4b7dff575becf1`;
   - trùng với `build_report.md` của Hương;
   - đã ghi trong `eval/questions/split_info.json`, mục `test2`.

   Script `eval/build_test2.py` chỉ được đổi đường dẫn. Chạy lại script trên Neo4j cho ra bộ câu giống hệt (cùng mã băm, cùng nội dung từng câu).
4. **Kiểm tra trước khi công bố:**
   - oracle test2 đạt 175/175;
   - không câu nào và không id nào trùng với dev, `dev_zero`, `dev_para`, test cũ;
   - kiểm tra rò rỉ `results/audit/leak_values_test2.json`: 0 tham số thực thể trùng với các bộ cũ. Chỉ trùng năm `2011`, nằm trong quy ước của bản v0 cũ, không thuộc prompt đã khóa, và chữ `the`.
5. **Không đọc mù** (quyết định ngày 12/12): xem `results/audit/doc_mu_test2.md`.
6. **Ghi vào báo cáo**, mục Threats to validity:
   - test2 bị công khai từ 24/11 đến lúc công bố;
   - code pipeline được khóa ở trạng thái ngày 23/11, trước khi lộ;
   - không có bước đọc mù.

## 5. Ghi chú về commit của các lượt chạy test2

Kế hoạch ngày 09/12 giả định mỗi file kết quả có trường `meta.commit`. Thực tế `eval/run_eval.py` ở tag (đã khóa, không được sửa) **không ghi** commit vào `meta`. Chỉ các cấu hình của pipeline đề xuất (`proposed`, `proposed_a`, `proposed_ab`, …) có `meta.commit`, do `eval/baselines/proposed.py` tự ghi: commit đang chạy, thêm `+dirty` nếu `eval/` có thay đổi chưa commit. File của B0, B1, B3, B2 và oracle không có trường này; `meta` của chúng chỉ có model, giờ chạy, mã băm bộ câu hỏi, mã băm schema, phiên bản thư viện và phiên bản Neo4j. Vì vậy nguồn gốc của mọi lượt được ghi riêng, theo cùng một cách:

- Các lượt test2 chạy từ một bản checkout riêng (git worktree) ở commit `8ae6383` (merge PR #23: code ở tag + test2). Không ai sửa `eval/` trong bản checkout này.
- `test2.json` được commit **sau** tag, nên commit của bản checkout khác `253b7ef`. Trước mỗi lượt, `scripts/run_test2.py` kiểm tra hai điều kiện, không đạt thì không chạy:
  - `git diff --stat freeze-cuoi-ky -- <các đường dẫn ở mục 3>` rỗng;
  - `git status --porcelain -- eval` rỗng.
- `python scripts/run_test2.py --provenance` ghi vào `results/audit/test2_provenance.json` cho từng file kết quả: mã băm SHA-256 của file (thêm một mã băm tính sau khi đổi CRLF thành LF, vì Git trên Windows đổi kiểu xuống dòng khi commit và checkout; 6 bản ghi đầu được bổ sung mã băm này lúc 12/12 khoảng 21:00, sau khi kiểm tra mã băm gốc vẫn khớp), commit của bản checkout, commit của tag, tag có nằm trong lịch sử của bản checkout không, kết quả hai phép kiểm trên, giờ bắt đầu và kết thúc lấy từ `meta`. Bản ghi được tạo lúc gom kết quả về (sau khi lượt chạy xong), từ chính bản checkout đã chạy.
- `eval/summarize_final.py` so mã băm của từng file kết quả với bản ghi này và in kết quả ở phần đầu `RESULTS.md`.

## 6. Ý kiến của thầy

Chưa có. Theo kế hoạch ngày 09/12, nhóm vẫn đang chờ ý kiến của thầy.
