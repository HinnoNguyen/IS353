# Tiến độ giai đoạn cuối kỳ – Nhóm 13

Bảng theo dõi các việc trong `GIAO_VIEC_CUOI_KY.md` (file giao việc của Bảo, gửi riêng, chưa có trong repo).

**Cách cập nhật:** làm xong việc nào thì sửa dòng của mình **trong cùng PR với việc đó**: đổi trạng thái, ghi bằng chứng
(số PR, commit, file, số liệu). Không ghi số liệu nào không có file trong `results/`.

Cập nhật lần cuối: **15/12/2026** (Bằng).

## Cập nhật 12/12

Từ 12/12, Bằng làm các việc còn lại theo kế hoạch cuối kỳ của Bảo (`VIEC_CON_LAI_CUOI_KY.md`, 09/12):

- Đã chạy thử 3 câu dev cho cả 10 cấu hình: không có lỗi.
- Đã tạo tag `freeze-cuoi-ky` trên `253b7ef`. Code pipeline ở tag giống hệt `83ba59b` (23/11).
- Đã đóng PR #21 và xóa nhánh `huong/test2-nhap`. Sự cố được ghi ở `results/audit/su_co_test2.md`.
- Đã công bố test2 kèm mã băm `46780d6a…`. Bộ này chính là bản Hương xây ngày 24/11, oracle 175/175.
- Không đọc mù: xem `results/audit/doc_mu_test2.md`.
- Việc chạy test2 dùng `scripts/run_test2.py`. Script chạy cả 25 lượt của mục 5.1 và tự đổi key Groq khi một key hết
  hạn mức ngày.
- Kết quả test2 đã có (file trong `results/runs/test2/`): B0 0/175; B1 (20b) đủ 3 lượt: 73/175, 67/175, 70/175; B2 (20b) đủ 3 lượt: 71/175, 62/175, 71/175; B3 (120b) đủ
  3 lượt: 111/175, 112/175, 108/175; (A) trên 20b (`proposed_a`) đủ 3 lượt: 123/175, 125/175, 125/175; (A)+(B) trên 20b (`proposed_ab`) đủ 3 lượt: 131/175, 135/175, 129/175;
  (A)+(B)+(C) trên 20b (`proposed_abc`) đủ 3 lượt: 138/175, 142/175, 134/175;
  pipeline đầy đủ (20b) đủ 3 lượt: 149/175, 149/175, 147/175; bỏ (A) trên 20b (`proposed_no_a`) 148/175; pipeline đầy đủ (120b) đủ 3 lượt:
  169/175, 169/175, 170/175. 13/12: lượt 1 đã đủ cả 10 cấu hình. 15/12: xong cả 25 lượt có gọi LLM, `results/final/` sinh từ 27 lượt (thêm B0 và oracle).
  Nguồn gốc từng file ghi ở `results/audit/test2_provenance.json`.
- Kiểm tra gợi ý (B): code (B) đã khóa bỏ qua lỗi Neo4j, nên `eval/audit/check_hints.py` tính lại gợi ý của mọi câu và
  so với từng lượt có (B); 15/12, đủ 13 lượt có (B): không lượt nào khác (`results/audit/goi_y_b_test2.md`).
- 15/12: lượt `proposed_abc` (20b) lượt 2 dừng 3 lần ở câu PA-12-03: Cypher của model làm Neo4j 5.26 bị
  StackOverflowError nhưng Neo4j không gửi được lỗi về client, client chờ 120 s rồi báo ServiceUnavailable, và
  `run_eval.py` (đã khóa) dừng cả lượt. Thêm `scripts/run_eval_guard.py` (gọi đúng `run_eval.py` đã khóa; Cypher của
  model làm Neo4j bỏ kết nối 2 lần thì gán `execution_error`); 3 lượt cuối chạy qua bọc này (`run_with` trong bản ghi
  nguồn gốc). Bọc đã phải chạy lại đúng câu này, ở cả 2 lần chạy lệnh của lượt (lần đầu dừng giữa chừng vì key hết hạn
  mức): lần đầu Neo4j vẫn bỏ kết nối, bọc chạy lại Cypher trên kết nối mới, lần này Neo4j dừng truy vấn đúng hạn và
  `run_eval.py` gán `timeout`. Chưa câu nào lỗi kết nối cả 2 lần, nên không câu nào bị gán `execution_error` theo cách
  này và chưa có `judge_guard_test2.json`. Hai lượt còn lại chạy qua bọc không gặp lỗi kết nối. (Sửa 15/12: bản trước
  ghi nhầm là bọc không phải ra tay lần nào.)
- Hạn mức Groq: 7 tài khoản (Bằng và 6 key mượn), chỉ dùng gói miễn phí. Khi mọi key hết hạn mức ngày, script chờ hạn
  mức hồi lại rồi chạy tiếp; câu đã chấm nằm trong cache nên không mất.
- Demo Streamlit (PR #24) đã chạy thử theo mục 8.3 của kế hoạch: 8/8 câu đúng, 2 ca lỗi báo rõ
  (`results/audit/kiem_tra_demo.md`).
- `README.md` viết lại theo mục 9 của kế hoạch; thêm `requirements-lock.txt` (phiên bản đã cài trong `.venv`).

Các dòng dưới đây được kiểm trên `main` (`e20382e`) và PR #16 ngày 19/11, trừ những chỗ ghi "12/12".

Ký hiệu: ✅ xong · ⚠️ xong nhưng còn vấn đề · 🔄 đang làm · ⏳ chưa đến hạn · ❌ quá hạn, chưa làm · ❓ không kiểm được qua repo

## Mốc

| Ngày | Mốc |
|---|---|
| 15/11 | (A), (B), (C), (D) hoàn chỉnh trên dev; `dev_zero`; sửa báo cáo audit (T62a, T62b) |
| 19/11 | Tích hợp xong; mỗi cấu hình mục 3.2 chạy 1 lượt trên dev; tỉ lệ sửa nhầm trên `dev_zero` |
| **22/11** | **Khóa pipeline** (tag `freeze-cuoi-ky` trên `main`), không lùi được |
| 23–25/11 | Ân, Vũ đọc mù test2; Khôi kiểm tra rò rỉ; 25/11 Bảo commit `test2.json` kèm mã băm |
| 26/11–6/12 | Chạy test2 (T64): ưu tiên 1 trước 30/11, ưu tiên 2 trước 4/12 |
| 7–13/12 | Bảng kết quả (Khôi), E2 + E4 (Ân), phần báo cáo của từng người |
| 14–27/12 | Báo cáo, slide (Bảo, Hương) |

## Việc cần làm ngay (trước 22/11)

1. **Ân – sửa (B):** ✅ Đã sửa xong: khi tên khớp chính xác nhiều loại (như "France" vừa là Country vừa là Tag), liệt kê
   đầy đủ các loại ứng viên để model lựa chọn theo ngữ cảnh. 10/10 câu AG-01 trên dev và 2/2 câu AG-01 trên dev_zero đều
   được bao phủ 100%. Recall đạt 100,0% trên cả dev và dev_zero; đã lưu kết quả vào `results/entity_link_dev.json` và `results/entity_link_dev.md`.
2. **Bảo – review và merge PR #16 (T35)** rồi tạo tag khi Bằng báo cấu hình chạy được. Từ PR #10 đến #15, chưa PR nào
   có review trên GitHub (#12, #13 do chính tác giả merge; #11 vào `main` kèm PR #12).
3. **Cả nhóm – kết quả dev 1 lượt cho các cấu hình còn lại của mục 3.2**, chạy **sau khi (B) đã sửa** (các cấu hình có B
   đổi prompt). Mỗi lượt dev tốn khoảng 150K token (≈ 3/4 hạn mức ngày của 1 key). Đề xuất chia theo T64:

   | Người | Chạy trên dev | Model |
   |---|---|---|
   | Bằng | `proposed` (dev và dev_zero), `proposed_no_a` (dev và dev_zero) | gpt-oss-20b |
   | Khôi | ✅ `proposed_ab` (90/92) | gpt-oss-20b |
   | Vũ | ✅ `b1_zeroshot` (B3: 75/92), `proposed` (92/92) | gpt-oss-120b |

   `proposed_a` và `proposed_abc` dùng cùng prompt sinh Cypher với `proposed_ad` và `proposed`, nên có thể lấy
   `first_cypher` của hai lượt đó thay vì chạy riêng (chờ Bảo đồng ý).

   ```bash
   python eval/run_eval.py --baseline <module> --model <model> --split dev --run 1 --interleave
   python eval/audit/misrepair.py results/runs/dev_zero/<module>__<model>__run1.json   # cấu hình có (D)
   ```

## Khi kéo code về

```bash
cd DoAn
git pull
python -m pip install pytest              # tests/test_judge.py cần pytest
python scripts/create_fulltext_index.py   # một lần: full-text index cho (B)
python -m unittest discover -s tests -v   # phải đạt hết (2 ca xfail của test_judge là cố ý)
```

Cài lại cả `requirements.txt` sẽ đổi phiên bản `groq` (đang ghim 0.37.1); bản này vẫn hỗ trợ `reasoning_effort` mà (D) dùng.

## Theo từng người

### Bảo

| Việc | Hạn | Trạng thái | Bằng chứng / ghi chú |
|---|---|---|---|
| Merge kết quả giữa kỳ và 3 nhánh audit | tuần 9/11 | ✅ | PR #6–#9 merge ngày 9/11 |
| Điều phối, review PR | – | ⚠️ | PR #10 do Bảo mở và merge; #11 vào `main` kèm PR #12 (Ân merge); #12, #13 do tác giả tự merge; #15 do HinnoNguyen mở và merge; không PR nào có review |
| Tag `freeze-cuoi-ky` | 22/11 | ✅ | 12/12: Bằng tạo trên `253b7ef`; code pipeline giống `83ba59b` (23/11) |
| Commit `test2.json`, template, mã băm trong `split_info.json` | 25/11 | ✅ | 12/12: Bằng công bố, mã băm `46780d6a…`, oracle 175/175 |
| Gửi `GIAO_VIEC_CHUNG.md` cho Bằng; key Groq cho mượn khi thiếu | – | ❓ | |
| Báo cáo, slide | 14–27/12 | 🔄 | 12/12: Bằng viết theo kế hoạch 09/12; slide dựng bằng script từ `results/final/RESULTS.md`; bản nháp chưa đưa vào repo |

### Khôi

| Việc | Hạn | Trạng thái | Bằng chứng / ghi chú |
|---|---|---|---|
| T31 (A) schema sạch | 15/11 | ✅ | PR #10, `eval/proposed/schema_a.py` (~1.033 token, 7 quy ước có nguồn) |
| T25 kiểm thử `judge` | 15/11 | ✅ | PR #10 và #15, `tests/test_judge.py` (có 2 ca xfail ghi nhận hành vi `judge`) |
| T60 gold rỗng và split mới | 15/11 | ✅ | PR #10; oracle `dev_zero` 20/20 |
| Chạy `proposed_ab` (`gpt-oss-20b`) trên dev | 25/11 | ✅ | `results/runs/dev/proposed_ab__openai-gpt-oss-20b__run1.json` (90/92 = 97,8%; lookup 17/17, aggr 20/20, multi 20/20, path 15/16, temp 18/19; 0 llm_error) |
| T61 bảng kết quả cuối (`summarize.py --split test2`) | 13/12 | 🔄 | `eval/summarize_final.py` (PR #24, Bằng); chờ đủ các lượt test2 |
| Kiểm tra rò rỉ test2 | 27–28/11 | ✅ | 12/12: Bằng chạy script này, 0 tham số thực thể trùng (`results/audit/leak_values_test2.json`). Trước đó Khôi đã chuẩn bị sẵn `eval/audit/leak_values.py --splits test2` (quét đủ 13 đoạn prompt đã khóa + kiểm tra trùng thực thể với `dev`/`dev_para`/`dev_zero`/`test` cũ, tự lưu báo cáo riêng vào `DoAn/private/leak_test2.{json,md}`); chờ nhận `test2` |

### Ân

| Việc | Hạn | Trạng thái | Bằng chứng / ghi chú |
|---|---|---|---|
| T32 (B) liên kết thực thể | 15/11 (sửa 23/11) | ✅ | Đã sửa lỗi Country → Tag triệt để: liệt kê đủ các ứng viên (Country, City, Tag, Person) cho mọi thực thể đa hình. Kiểm thử 20/20 test đạt (87/87 toàn repo). Dev: P = 90,74%, R = 100,0%, F1 = 95,15%, phủ 92/92 câu (100%). Dev_zero: P = 90,0%, R = 100,0%, F1 = 94,74%, phủ 20/20 câu (100%). Người không có trong DB → 0 gợi ý (đúng). Đã lưu số liệu vào `results/entity_link_dev.json`, `results/entity_link_metrics.json`, `results/entity_link_dev.md` |
| T62a sửa báo cáo T57 | 15/11 | ✅ | `results/audit/chat_luong.md`: tách nhóm (i)/(ii), bỏ bảng "EX khi bỏ câu mơ hồ", ghi rõ "loại khỏi mẫu số", 0 câu/id test. Gửi Hương danh sách template: ✅ (đã lập `docs/DANH_SACH_LOI_NGON_NGU_TEMPLATES_GUI_HUONG.md` chi tiết 25 template cũ và 4 khuyến nghị Test2) |
| T63 đọc mù test2 | 23–25/11 | – | bỏ, quyết định 12/12 (`results/audit/doc_mu_test2.md`) |
| E2 + E4 | 7–13/12 | 🔄 | 12/12: Bằng làm. E2 lấy từ bảng T4, T5 của `eval/summarize_final.py`. E4: 14/12 đã gán nhãn đủ 192 câu sai (đa số lượt, đủ 3 lượt) của B1 (20b), B3 (120b) và pipeline đầy đủ (20b) trong `results/final/e4_cau_sai.csv`, bảng E4 trong `results/final/RESULTS.md`. Nhãn E4 do LLM (Claude) gán, không có người duyệt; mục E4 của `RESULTS.md` và báo cáo ghi rõ |
| (thêm) module mỏng `proposed_ab`, `proposed_abc`, `proposed_abd` | – | ✅ | PR #12 |

### Vũ

| Việc | Hạn | Trạng thái | Bằng chứng / ghi chú |
|---|---|---|---|
| T33 (C) few-shot | 15/11 | ✅ | PR #13: `eval/proposed/fewshot_c.py`, kho ví dụ chỉ từ `dev.json`, tự bỏ ví dụ cùng template (cả câu `dev_zero`, `dev_para`), test đạt |
| T24 sửa B2 | 15/11 | ✅ | dev: không ra Cypher 12/92 → 0/92, đúng 48 → 51; giữ cấu hình mặc định của chain; ghim phiên bản thư viện |
| T62b sửa báo cáo T55 | 15/11 | ✅ | `results/audit/do_kho.md`: bỏ "40–54%", "68–72%", Spider, "chứng minh"; Google-BLEU/Exact Match; CypherBench GPT-4o 60,18%, Claude 3.5 Sonnet 61,58% |
| Chạy B3 và `proposed` (`gpt-oss-120b`) trên dev | 25/11 | ✅ | `b1_zeroshot__openai-gpt-oss-120b__run1.json` (75/92); `proposed__openai-gpt-oss-120b__run1.json` (92/92, trước sửa 89/92, cứu 3, sửa nhầm 0/89 = 0,0%, 1,03 LLM/câu; commit `ad93bc6`) |
| T63 đọc mù test2 | 23–25/11 (27–28/11) | – | bỏ, quyết định 12/12 (`results/audit/doc_mu_test2.md`) |
| E3 (`proposed` trên 120b) | 26/11–6/12 | ✅ | 12/12: Bằng chạy đủ 3 lượt: 169/175, 169/175, 170/175 (`proposed__openai-gpt-oss-120b__run{1,2,3}.json`) |

### Bằng

| Việc | Hạn | Trạng thái | Bằng chứng / ghi chú |
|---|---|---|---|
| T34 (D) có xét rỗng/0 | 15/11 | ✅ | PR #11 (vào `main` qua PR #12) và PR #16: `eval/proposed/repair_d.py`; chi tiết `results/audit/repair_d/README.md` |
| T59 `dev_zero` | 15/11 | ✅ | `eval/questions/dev_zero.json`: 20 câu, 2 câu × 10 template dev, không trùng tham số test cũ; oracle 20/20 |
| T35 tích hợp, cấu hình bậc thang | 19/11 | 🔄 | PR #16: ghép (C), thêm `proposed_a`, `proposed_no_a`; 4 cấu hình chạy thử trên dev đều chạy được. Còn: kết quả dev các cấu hình (mục trên) |
| Review PR (A), (B), (C) | – | ❌ | chưa có review trên GitHub; kiểm code 19/11 tìm ra lỗi Country → Tag của (B) |
| Báo Bảo khóa pipeline | 22/11 | ✅ | 12/12: Bằng tự tạo tag |
| T64 chạy test2: `proposed` (20b), `proposed_no_a` | 26/11–6/12 | ✅ | 12/12–15/12: Bằng chạy cả 25 lượt có gọi LLM của kế hoạch bằng `scripts/run_test2.py` (xem "Cập nhật 12/12"); mọi cấu hình dùng LLM đủ 3 lượt, trừ `proposed_no_a` (1 lượt theo kế hoạch) |
| Phần báo cáo (D) và tích hợp | 13/12 | 🔄 | 12/12: viết cùng cả báo cáo |
| Demo Streamlit (kế hoạch 09/12, mục 8) | 15–18/12 | ✅ | PR #24; chạy thử 12/12: `results/audit/kiem_tra_demo.md`, script `scripts/check_demo.py` |
| README "chạy lại" (kế hoạch 09/12, mục 9) | 22/12 | ✅ | 12/12: `README.md`, `requirements-lock.txt` |

### Hương

| Việc | Hạn | Trạng thái | Bằng chứng / ghi chú |
|---|---|---|---|
| T58 xây test2, giữ kín | bản nháp 22/11 | ⚠️ | xong 24/11, nhưng bản nháp nằm công khai trên nhánh `huong/test2-nhap` (PR #21) đến 12/12, xem `results/audit/su_co_test2.md`; công bố 12/12 |
| Tổ chức đọc mù, `results/audit/doc_mu_test2.md` | 23–25/11 | – | bỏ, quyết định 12/12 |
| Phần báo cáo về cách xây test2 | 13/12 | 🔄 | 12/12: Bằng viết dựa trên `results/audit/test2_build_report.md` và `test2_bao_cao_huong.md` |

## Kết quả đã có (gpt-oss-20b, lượt 1; test cũ chỉ để chẩn đoán)

| Cấu hình | dev (92 câu) | dev_zero (20 câu) | Ghi chú |
|---|---|---|---|
| B0 rule-based | 92/92 | – | luật viết từ chính dev |
| B1 zero-shot | 53/92 | – | |
| B2 GraphCypherQAChain | 51/92 | – | sau T24 |
| Chỉ (A) (`first_cypher` của `proposed_ad`) | 84/92 | – | PR #16 |
| A + B (`proposed_ab`) | 90/92 (97,8%) | – | `proposed_ab__openai-gpt-oss-20b__run1.json` (lookup 17/17, aggr 20/20, multi 20/20, path 15/16, temp 18/19; chạy sau khi sửa B, `40740a0`) |
| A + D (`proposed_ad`) | 87/92, sửa nhầm 0/84 | 19/20, sửa nhầm 0/19 | PR #16; `dev_zero` ở `results/audit/repair_d/` |
| A + B + C + D (`proposed`) | chưa chạy | 20/20, sửa nhầm 0/18 | PR #16; chạy trước khi sửa lỗi (B), cần chạy lại |
| B3 zero-shot (`gpt-oss-120b`, lượt 1) | 75/92 | – | `b1_zeroshot__openai-gpt-oss-120b__run1.json` (lookup 17/17, aggr 9/20, multi 18/20, path 13/16, temp 18/19) |
| A + B + C + D (`proposed`, `gpt-oss-120b`, lượt 1) | 92/92, sửa nhầm 0/89 | – | `proposed__openai-gpt-oss-120b__run1.json` (trước sửa 89/92, cứu 3, 1,03 LLM/câu; chạy sau khi sửa B, `ad93bc6`) |
