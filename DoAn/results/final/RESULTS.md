# Kết quả cuối kỳ – tập `test2`

Sinh tự động bởi `eval/summarize_final.py` từ các file trong `results/runs/test2/`; không sửa tay. Số liệu chỉ lấy từ các file đó.

## Thông tin chung

- Mã băm câu hỏi trong các lượt: `46780d6aabb01eddbd4d9666385097d3ca6b5ffff89429659f4b7dff575becf1` (26 lượt); `split_info.json`: `46780d6aabb01eddbd4d9666385097d3ca6b5ffff89429659f4b7dff575becf1` → khớp
- Tag `freeze-cuoi-ky`: commit `253b7efb23ad61f2100ba415c074d23e7d1703a4`
- Nguồn gốc lượt chạy (`run_eval.py` ở tag không ghi commit vào `meta`; xem `results/audit/test2_provenance.json`): 26/26 file khớp mã băm với bản ghi, chạy từ commit `8ae6383` (26); code pipeline giống tag và `eval/` sạch ở mọi file này
- Model: `none`, `openai/gpt-oss-120b`, `openai/gpt-oss-20b`
- Temperature 0, timeout 30 s, Neo4j chỉ đọc (xem `meta` của từng file).

Phiên bản thư viện ghi trong các lượt:

- 26 lượt: groq 0.37.1, langchain-groq 1.1.3, langchain-neo4j 0.11.0, neo4j 6.4.1, python 3.12.3, python-dotenv 1.2.4

<details><summary>Ngày chạy của từng lượt</summary>

| Cấu hình | Lượt | File | Gọi LLM từ | đến | Số câu |
|---|---|---|---|---|---|
| B0 rule-based | 1 | `b0_rulebased__none__run1.json` | 2026-12-12T19:47 | 2026-12-12T19:47 | 175 |
| B1 zero-shot (20b) | 1 | `b1_zeroshot__openai-gpt-oss-20b__run1.json` | 2026-12-12T19:47 | 2026-12-12T20:02 | 175 |
| B1 zero-shot (20b) | 2 | `b1_zeroshot__openai-gpt-oss-20b__run2.json` | 2026-12-13T11:57 | 2026-12-13T12:15 | 175 |
| B1 zero-shot (20b) | 3 | `b1_zeroshot__openai-gpt-oss-20b__run3.json` | 2026-12-14T15:40 | 2026-12-14T15:56 | 175 |
| B2 LangChain (20b) | 1 | `b2_langchain__openai-gpt-oss-20b__run1.json` | 2026-12-12T20:02 | 2026-12-12T20:22 | 175 |
| B2 LangChain (20b) | 2 | `b2_langchain__openai-gpt-oss-20b__run2.json` | 2026-12-13T12:15 | 2026-12-13T12:35 | 175 |
| B2 LangChain (20b) | 3 | `b2_langchain__openai-gpt-oss-20b__run3.json` | 2026-12-14T15:57 | 2026-12-14T16:17 | 175 |
| B3 zero-shot (120b) | 1 | `b1_zeroshot__openai-gpt-oss-120b__run1.json` | 2026-12-12T19:47 | 2026-12-12T20:03 | 175 |
| B3 zero-shot (120b) | 2 | `b1_zeroshot__openai-gpt-oss-120b__run2.json` | 2026-12-12T20:34 | 2026-12-12T20:55 | 175 |
| B3 zero-shot (120b) | 3 | `b1_zeroshot__openai-gpt-oss-120b__run3.json` | 2026-12-12T20:56 | 2026-12-12T21:15 | 175 |
| B1 + (A) (20b) | 1 | `proposed_a__openai-gpt-oss-20b__run1.json` | 2026-12-12T20:22 | 2026-12-12T20:52 | 175 |
| B1 + (A) (20b) | 2 | `proposed_a__openai-gpt-oss-20b__run2.json` | 2026-12-13T12:36 | 2026-12-13T13:07 | 175 |
| B1 + (A) (20b) | 3 | `proposed_a__openai-gpt-oss-20b__run3.json` | 2026-12-14T16:17 | 2026-12-14T16:44 | 175 |
| A + B (20b) | 1 | `proposed_ab__openai-gpt-oss-20b__run1.json` | 2026-12-12T21:45 | 2026-12-12T22:14 | 175 |
| A + B (20b) | 2 | `proposed_ab__openai-gpt-oss-20b__run2.json` | 2026-12-14T17:29 | 2026-12-14T18:10 | 175 |
| A + B (20b) | 3 | `proposed_ab__openai-gpt-oss-20b__run3.json` | 2026-12-15T09:43 | 2026-12-15T10:12 | 175 |
| A + B + C (20b) | 1 | `proposed_abc__openai-gpt-oss-20b__run1.json` | 2026-12-12T22:14 | 2026-12-12T22:42 | 175 |
| A + B + C (20b) | 2 | `proposed_abc__openai-gpt-oss-20b__run2.json` | 2026-12-15T08:18 | 2026-12-15T09:43 | 175 |
| A + B + C (20b) | 3 | `proposed_abc__openai-gpt-oss-20b__run3.json` | 2026-12-15T10:12 | 2026-12-15T10:43 | 175 |
| Đầy đủ A+B+C+D (20b) | 1 | `proposed__openai-gpt-oss-20b__run1.json` | 2026-12-12T20:52 | 2026-12-12T21:45 | 175 |
| Đầy đủ A+B+C+D (20b) | 2 | `proposed__openai-gpt-oss-20b__run2.json` | 2026-12-13T13:07 | 2026-12-14T15:40 | 175 |
| Đầy đủ A+B+C+D (20b) | 3 | `proposed__openai-gpt-oss-20b__run3.json` | 2026-12-14T16:45 | 2026-12-14T17:29 | 175 |
| B + C + D, không A (20b) | 1 | `proposed_no_a__openai-gpt-oss-20b__run1.json` | 2026-12-12T22:42 | 2026-12-13T11:57 | 175 |
| Đầy đủ A+B+C+D (120b) | 1 | `proposed__openai-gpt-oss-120b__run1.json` | 2026-12-12T20:03 | 2026-12-12T20:34 | 175 |
| Đầy đủ A+B+C+D (120b) | 2 | `proposed__openai-gpt-oss-120b__run2.json` | 2026-12-12T21:15 | 2026-12-12T21:53 | 175 |
| Đầy đủ A+B+C+D (120b) | 3 | `proposed__openai-gpt-oss-120b__run3.json` | 2026-12-12T21:53 | 2026-12-12T22:21 | 175 |

</details>

## T1 – EX trên câu thường (%)

Câu thường = mọi câu trừ subset `zero` (150 câu). Ô = trung bình ± độ lệch chuẩn qua các lượt.

| Cấu hình | lookup (30) | aggregation (30) | multi_hop (30) | path (30) | temporal (30) | **Tổng (150)** | Lượt |
|---|---|---|---|---|---|---|---|
| B0 rule-based | 0,0 | 0,0 | 0,0 | 0,0 | 0,0 | **0,0** | 1 |
| B1 zero-shot (20b) | 38,9 ± 1,9 | 37,8 ± 3,8 | 28,9 ± 1,9 | 18,9 ± 1,9 | 35,6 ± 1,9 | **32,0 ± 1,3** | 3 |
| B2 LangChain (20b) | 56,7 ± 0,0 | 25,6 ± 6,9 | 15,6 ± 1,9 | 18,9 ± 6,9 | 36,7 ± 5,8 | **30,7 ± 2,9** | 3 |
| B3 zero-shot (120b) | 64,4 ± 1,9 | 48,9 ± 1,9 | 70,0 ± 0,0 | 50,0 ± 5,8 | 55,6 ± 1,9 | **57,8 ± 1,0** | 3 |
| B1 + (A) (20b) | 72,2 ± 1,9 | 57,8 ± 10,2 | 75,6 ± 7,7 | 52,2 ± 10,7 | 83,3 ± 5,8 | **68,2 ± 1,4** | 3 |
| A + B (20b) | 73,3 ± 3,3 | 74,4 ± 1,9 | 70,0 ± 3,3 | 56,7 ± 3,3 | 92,2 ± 6,9 | **73,3 ± 2,4** | 3 |
| A + B + C (20b) | 76,7 ± 3,3 | 68,9 ± 8,4 | 67,8 ± 5,1 | 72,2 ± 11,7 | 95,6 ± 5,1 | **76,2 ± 2,7** | 3 |
| Đầy đủ A+B+C+D (20b) | 96,7 ± 3,3 | 61,1 ± 9,6 | 74,4 ± 5,1 | 90,0 ± 5,8 | 92,2 ± 6,9 | **82,9 ± 0,8** | 3 |
| B + C + D, không A (20b) | 96,7 | 73,3 | 70,0 | 76,7 | 96,7 | **82,7** | 1 |
| Đầy đủ A+B+C+D (120b) | 100,0 ± 0,0 | 98,9 ± 1,9 | 94,4 ± 1,9 | 91,1 ± 3,8 | 100,0 ± 0,0 | **96,9 ± 0,8** | 3 |

## T2 – Câu có đáp án rỗng/0 và tỉ lệ sửa nhầm của (D)

EX trên 25 câu subset `zero` (%). Tỉ lệ sửa nhầm = số câu (D) làm hỏng / số câu có Cypher ban đầu đúng (eval/audit/misrepair.py); "được cứu" = sai thành đúng. Cột sửa nhầm và được cứu cộng qua các lượt.

| Cấu hình | EX câu zero | Lượt | Sửa nhầm (zero) | Sửa nhầm (mọi câu) | Được cứu (mọi câu) |
|---|---|---|---|---|---|
| B0 rule-based | 0,0 | 1 | – (không có D) | – (không có D) | – (không có D) |
| B1 zero-shot (20b) | 88,0 ± 4,0 | 3 | – (không có D) | – (không có D) | – (không có D) |
| B2 LangChain (20b) | 88,0 ± 4,0 | 3 | – (không có D) | – (không có D) | – (không có D) |
| B3 zero-shot (120b) | 94,7 ± 2,3 | 3 | – (không có D) | – (không có D) | – (không có D) |
| B1 + (A) (20b) | 88,0 ± 4,0 | 3 | – (không có D) | – (không có D) | – (không có D) |
| A + B (20b) | 86,7 ± 6,1 | 3 | – (không có D) | – (không có D) | – (không có D) |
| A + B + C (20b) | 94,7 ± 2,3 | 3 | – (không có D) | – (không có D) | – (không có D) |
| Đầy đủ A+B+C+D (20b) | 96,0 ± 0,0 | 3 | 0/67 = 0,0% (3 lượt) | 0/398 = 0,0% | 47 |
| B + C + D, không A (20b) | 96,0 | 1 | 0/23 = 0,0% (1 lượt) | 0/135 = 0,0% | 13 |
| Đầy đủ A+B+C+D (120b) | 96,0 ± 4,0 | 3 | 0/70 = 0,0% (3 lượt) | 0/474 = 0,0% | 34 |

## T3 – Chi phí

Độ trễ = thời gian sinh Cypher mỗi câu (`seconds`, gồm cả vòng sửa của (D) và thời gian chờ giới hạn theo phút của Groq khi bị 429), trên mọi câu và mọi lượt. Số lần gọi LLM lấy từ `info.llm_calls`; B1, B3 và B2 gọi đúng 1 lần mỗi câu (B2 chỉ gọi chuỗi sinh Cypher của GraphCypherQAChain), B0 không gọi.

| Cấu hình | Độ trễ TB (s) | Trung vị (s) | Gọi LLM TB/câu | Số câu × lượt |
|---|---|---|---|---|
| B0 rule-based | 0,0 | 0,0 | 0 | 175 |
| B1 zero-shot (20b) | 5,4 | 4,3 | 1 | 525 |
| B2 LangChain (20b) | 6,5 | 4,7 | 1 | 525 |
| B3 zero-shot (120b) | 6,2 | 4,6 | 1 | 525 |
| B1 + (A) (20b) | 9,6 | 6,9 | 1,00 | 525 |
| A + B (20b) | 9,2 | 6,9 | 1,00 | 525 |
| A + B + C (20b) | 9,8 | 8,9 | 1,00 | 525 |
| Đầy đủ A+B+C+D (20b) | 14,5 | 12,3 | 1,37 | 525 |
| B + C + D, không A (20b) | 9,6 | 5,9 | 1,31 | 175 |
| Đầy đủ A+B+C+D (120b) | 10,0 | 7,2 | 1,22 | 525 |

## T4 – Bậc thang (E2): thêm từng thành phần trên gpt-oss-20b (%)

EX trên câu thường, trung bình trên các lượt có ở mọi bậc (lượt 1, 2, 3). Trong ngoặc: mức tăng so với bậc trước (điểm %).

| Bậc | lookup | aggregation | multi_hop | path | temporal | **Tổng** |
|---|---|---|---|---|---|---|
| B1 (B1 zero-shot (20b)) | 38,9 | 37,8 | 28,9 | 18,9 | 35,6 | **32,0** |
| + (A) (B1 + (A) (20b)) | 72,2 (+33,3) | 57,8 (+20,0) | 75,6 (+46,7) | 52,2 (+33,3) | 83,3 (+47,8) | **68,2 (+36,2)** |
| + (B) (A + B (20b)) | 73,3 (+1,1) | 74,4 (+16,7) | 70,0 (-5,6) | 56,7 (+4,4) | 92,2 (+8,9) | **73,3 (+5,1)** |
| + (C) (A + B + C (20b)) | 76,7 (+3,3) | 68,9 (-5,6) | 67,8 (-2,2) | 72,2 (+15,6) | 95,6 (+3,3) | **76,2 (+2,9)** |
| + (D) (Đầy đủ A+B+C+D (20b)) | 96,7 (+20,0) | 61,1 (-7,8) | 74,4 (+6,7) | 90,0 (+17,8) | 92,2 (-3,3) | **82,9 (+6,7)** |

## T5 – Kiểm định McNemar (câu thường)

Mỗi câu tính là đúng nếu đúng ở đa số lượt của cấu hình đó. b = câu chỉ cấu hình thứ nhất đúng, c = câu chỉ cấu hình thứ hai đúng. "Có ý nghĩa" khi p < 0,05; còn lại ghi "chưa đủ bằng chứng".

| So sánh | Số câu | Cả hai đúng | b | c | Cả hai sai | Chênh EX (điểm %) | p | Kết luận |
|---|---|---|---|---|---|---|---|---|
| Đầy đủ A+B+C+D (20b) vs B1 zero-shot (20b) | 150 | 38 | 89 | 7 | 16 | +54,7 | < 0,0001 | có ý nghĩa |
| Đầy đủ A+B+C+D (20b) vs B1 + (A) (20b) | 150 | 91 | 36 | 14 | 9 | +14,7 | 0,0026 | có ý nghĩa |
| Đầy đủ A+B+C+D (20b) vs B3 zero-shot (120b) | 150 | 76 | 51 | 14 | 9 | +24,7 | < 0,0001 | có ý nghĩa |
| B1 + (A) (20b) vs B1 zero-shot (20b) | 150 | 37 | 68 | 8 | 37 | +40,0 | < 0,0001 | có ý nghĩa |
| A + B (20b) vs B1 + (A) (20b) | 150 | 83 | 28 | 22 | 17 | +4,0 | 0,4799 | chưa đủ bằng chứng |
| A + B + C (20b) vs A + B (20b) | 150 | 93 | 25 | 18 | 14 | +4,7 | 0,3604 | chưa đủ bằng chứng |
| Đầy đủ A+B+C+D (20b) vs A + B + C (20b) | 150 | 109 | 18 | 9 | 14 | +6,0 | 0,1221 | chưa đủ bằng chứng |
| Đầy đủ A+B+C+D (20b) vs B + C + D, không A (20b) | 150 | 109 | 18 | 15 | 8 | +2,0 | 0,7283 | chưa đủ bằng chứng |
| Đầy đủ A+B+C+D (120b) vs B3 zero-shot (120b) | 150 | 88 | 58 | 2 | 2 | +37,3 | < 0,0001 | có ý nghĩa |

## T6 – E3: pipeline trên model mạnh (gpt-oss-120b), câu thường (%)

| Cấu hình | lookup | aggregation | multi_hop | path | temporal | **Tổng (150)** | Lượt |
|---|---|---|---|---|---|---|---|
| B3 zero-shot (120b) | 64,4 ± 1,9 | 48,9 ± 1,9 | 70,0 ± 0,0 | 50,0 ± 5,8 | 55,6 ± 1,9 | **57,8 ± 1,0** | 3 |
| Đầy đủ A+B+C+D (120b) | 100,0 ± 0,0 | 98,9 ± 1,9 | 94,4 ± 1,9 | 91,1 ± 3,8 | 100,0 ± 0,0 | **96,9 ± 0,8** | 3 |
| B1 zero-shot (20b) | 38,9 ± 1,9 | 37,8 ± 3,8 | 28,9 ± 1,9 | 18,9 ± 1,9 | 35,6 ± 1,9 | **32,0 ± 1,3** | 3 |
| Đầy đủ A+B+C+D (20b) | 96,7 ± 3,3 | 61,1 ± 9,6 | 74,4 ± 5,1 | 90,0 ± 5,8 | 92,2 ± 6,9 | **82,9 ± 0,8** | 3 |
| Chênh (đầy đủ 120b − B3) | 35,6 | 50,0 | 24,4 | 41,1 | 44,4 | **39,1** | |

## T7 – Phân bố nhãn (lượt 1, mọi câu)

| Cấu hình | correct | wrong_result | empty_result | execution_error | timeout | no_cypher | llm_error | Số câu |
|---|---|---|---|---|---|---|---|---|
| B0 rule-based | 0 | 0 | 0 | 0 | 0 | 175 | 0 | 175 |
| B1 zero-shot (20b) | 73 | 42 | 38 | 20 | 0 | 2 | 0 | 175 |
| B2 LangChain (20b) | 71 | 45 | 47 | 12 | 0 | 0 | 0 | 175 |
| B3 zero-shot (120b) | 111 | 23 | 23 | 17 | 1 | 0 | 0 | 175 |
| B1 + (A) (20b) | 123 | 18 | 13 | 15 | 0 | 6 | 0 | 175 |
| A + B (20b) | 131 | 14 | 10 | 15 | 1 | 4 | 0 | 175 |
| A + B + C (20b) | 138 | 11 | 12 | 14 | 0 | 0 | 0 | 175 |
| Đầy đủ A+B+C+D (20b) | 149 | 9 | 13 | 4 | 0 | 0 | 0 | 175 |
| B + C + D, không A (20b) | 148 | 17 | 8 | 2 | 0 | 0 | 0 | 175 |
| Đầy đủ A+B+C+D (120b) | 169 | 4 | 2 | 0 | 0 | 0 | 0 | 175 |

## T8 – Chẩn đoán: test cũ (giữa kỳ) so với test2 (%)

Test cũ không còn độc lập nên chỉ dùng để chẩn đoán độ khó, không dùng để kết luận. EX trên toàn bộ 150 câu test cũ và 150 câu thường của test2.

| Cấu hình | Test cũ | Lượt | test2 | Lượt |
|---|---|---|---|---|
| B1 zero-shot (20b) | 48,3 ± 0,5 | 2 | 32,0 ± 1,3 | 3 |
| B3 zero-shot (120b) | 78,9 ± 1,7 | 3 | 57,8 ± 1,0 | 3 |
| B2 LangChain (20b) | 26,7 | 1 | 30,7 ± 2,9 | 3 |
| B0 rule-based | 0,0 | 1 | 0,0 | 1 |

## E4 – Nguyên nhân lỗi (nhãn do LLM gán)

Từ `results/final/e4_cau_sai.csv`: 192/192 dòng đã gán nhãn. Mỗi dòng là một câu sai (ở đa số lượt) của một cấu hình. Nhãn do một LLM (Claude) gán theo định nghĩa nhãn của nhóm (T57), không phải do người gán tay và không có người duyệt lại, nên bảng chỉ dùng để mô tả xu hướng: `be_mat` = logic đúng nhưng viết sai giá trị (dấu `_`, tách họ tên); `model_sai` = sai logic hoặc cú pháp truy vấn; `mo_ho` = câu hỏi có hơn một cách hiểu; `gold_sai` = Cypher gold sai; `cham_qua_chat` = đúng ý nhưng bị chấm sai vì cách trình bày. Câu có nhiều lỗi lấy một nhãn theo thứ tự `gold_sai` > `mo_ho` > `cham_qua_chat` > `be_mat` > `model_sai`; khi các lượt sai theo kiểu khác nhau, nhãn theo lỗi có ở đa số lượt (cột `ghi_chu` ghi rõ, ví dụ "2/3 lượt").

| Nhãn | B1 zero-shot (20b) | B3 zero-shot (120b) | Đầy đủ A+B+C+D (20b) |
|---|---|---|---|
| `model_sai` | 58 | 19 | 21 |
| `mo_ho` | 0 | 0 | 0 |
| `gold_sai` | 0 | 0 | 0 |
| `cham_qua_chat` | 10 | 4 | 1 |
| `be_mat` | 39 | 38 | 2 |
| (chưa gán) | 0 | 0 | 0 |

## Hình

![ex_total.png](ex_total.png)
![ladder.png](ladder.png)
![latency_vs_ex.png](latency_vs_ex.png)
