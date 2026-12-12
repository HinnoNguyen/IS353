# Kết quả cuối kỳ – tập `dev`

Sinh tự động bởi `eval/summarize_final.py` từ các file trong `results/runs/dev/`; không sửa tay. Số liệu chỉ lấy từ các file đó.

## Thông tin chung

- Mã băm câu hỏi trong các lượt: `03a2e19f79ed1c58278f98cebce1f61427ab58a8aea7f90cef60576cc55aee26` (8 lượt)
- Tag `freeze-cuoi-ky`: commit `253b7efb23ad61f2100ba415c074d23e7d1703a4`
- Commit ghi trong các lượt: `(baseline không ghi)` (5), `0aceba8a6ee93dab86b54e8edcbfea126f913e3a` (1), `ad93bc6011c4b17ec15bf0b5bf09726bf8a66bbd` (1), `66ab2cda0df1fa3c04a743f858156d6d4926df90` (1)
- Model: `none`, `openai/gpt-oss-120b`, `openai/gpt-oss-20b`
- Temperature 0, timeout 30 s, Neo4j chỉ đọc (xem `meta` của từng file).

Phiên bản thư viện ghi trong các lượt:

- 3 lượt: groq 1.7.0, neo4j 6.4.1, python 3.12.3, python-dotenv 1.2.4
- 3 lượt: groq 0.37.1, langchain-groq 1.1.3, langchain-neo4j 0.11.0, neo4j 6.4.1, python 3.13.7, python-dotenv 1.2.4
- 1 lượt: groq 1.7.0, neo4j 6.4.1, python 3.13.7, python-dotenv 1.2.4
- 1 lượt: groq 1.7.0, neo4j 6.4.1, python 3.11.9, python-dotenv 1.2.2

<details><summary>Ngày chạy của từng lượt</summary>

| Cấu hình | Lượt | File | Gọi LLM từ | đến | Số câu |
|---|---|---|---|---|---|
| B0 rule-based | 1 | `b0_rulebased__none__run1.json` | 2026-10-30T14:12 | 2026-10-30T14:12 | 92 |
| B1 zero-shot (20b) | 1 | `b1_zeroshot__openai-gpt-oss-20b__run1.json` | 2026-10-20T16:13 | 2026-10-20T16:23 | 92 |
| B2 LangChain (20b) | 1 | `b2_langchain__openai-gpt-oss-20b__run1.json` | 2026-11-16T15:46 | 2026-11-16T15:58 | 92 |
| B3 zero-shot (120b) | 1 | `b1_zeroshot__openai-gpt-oss-120b__run1.json` | 2026-11-23T20:56 | 2026-11-23T21:03 | 92 |
| A + B (20b) | 1 | `proposed_ab__openai-gpt-oss-20b__run1.json` | 2026-11-25T22:49 | 2026-11-25T23:11 | 92 |
| Đầy đủ A+B+C+D (120b) | 1 | `proposed__openai-gpt-oss-120b__run1.json` | 2026-11-23T21:03 | 2026-11-23T21:13 | 92 |
| A + D (20b, chỉ dev) | 1 | `proposed_ad__openai-gpt-oss-20b__run1.json` | 2026-11-16T14:19 | 2026-11-19T10:39 | 92 |
| Proposed v0 (20b, giữa kỳ) | 1 | `proposed_v0__openai-gpt-oss-20b__run1.json` | 2026-10-21T09:44 | 2026-10-22T08:43 | 92 |

</details>

## T1 – EX trên câu thường (%)

Câu thường = mọi câu trừ subset `zero` (92 câu). Ô = trung bình ± độ lệch chuẩn qua các lượt.

| Cấu hình | lookup (17) | aggregation (20) | multi_hop (20) | path (16) | temporal (19) | **Tổng (92)** | Lượt |
|---|---|---|---|---|---|---|---|
| B0 rule-based | 100,0 | 100,0 | 100,0 | 100,0 | 100,0 | **100,0** | 1 |
| B1 zero-shot (20b) | 82,4 | 45,0 | 60,0 | 31,2 | 68,4 | **57,6** | 1 |
| B2 LangChain (20b) | 94,1 | 10,0 | 50,0 | 31,2 | 94,7 | **55,4** | 1 |
| B3 zero-shot (120b) | 100,0 | 45,0 | 90,0 | 81,2 | 94,7 | **81,5** | 1 |
| A + B (20b) | 100,0 | 100,0 | 100,0 | 93,8 | 94,7 | **97,8** | 1 |
| Đầy đủ A+B+C+D (120b) | 100,0 | 100,0 | 100,0 | 100,0 | 100,0 | **100,0** | 1 |
| A + D (20b, chỉ dev) | 100,0 | 90,0 | 100,0 | 87,5 | 94,7 | **94,6** | 1 |
| Proposed v0 (20b, giữa kỳ) | 100,0 | 95,0 | 100,0 | 100,0 | 100,0 | **98,9** | 1 |

## T2 – Câu có đáp án rỗng/0 và tỉ lệ sửa nhầm của (D)

Tập này không có câu subset `zero`.

## T3 – Chi phí

Độ trễ = thời gian sinh Cypher mỗi câu (`seconds`, gồm cả vòng sửa của (D) và thời gian chờ giới hạn theo phút của Groq khi bị 429), trên mọi câu và mọi lượt. Số lần gọi LLM lấy từ `info.llm_calls`; B1, B3 và B2 gọi đúng 1 lần mỗi câu (B2 chỉ gọi chuỗi sinh Cypher của GraphCypherQAChain), B0 không gọi.

| Cấu hình | Độ trễ TB (s) | Trung vị (s) | Gọi LLM TB/câu | Số câu × lượt |
|---|---|---|---|---|
| B0 rule-based | 0,0 | 0,0 | 0 | 92 |
| B1 zero-shot (20b) | 6,8 | 7,5 | 1 | 92 |
| B2 LangChain (20b) | 7,2 | 9,4 | 1 | 92 |
| B3 zero-shot (120b) | 4,5 | 2,4 | 1 | 92 |
| A + B (20b) | 7,2 | 5,5 | 1,00 | 92 |
| Đầy đủ A+B+C+D (120b) | 6,2 | 5,3 | 1,03 | 92 |
| A + D (20b, chỉ dev) | 9,6 | 10,9 | 1,08 | 92 |
| Proposed v0 (20b, giữa kỳ) | 5,2 | 2,5 | 1,11 | 92 |

## T4 – Bậc thang (E2): thêm từng thành phần trên gpt-oss-20b (%)

Chưa đủ lượt chung cho mọi bậc (thiếu: B1 + (A) (20b), A + B + C (20b), Đầy đủ A+B+C+D (20b)).

## T5 – Kiểm định McNemar (câu thường)

Mỗi câu tính là đúng nếu đúng ở đa số lượt của cấu hình đó. b = câu chỉ cấu hình thứ nhất đúng, c = câu chỉ cấu hình thứ hai đúng. "Có ý nghĩa" khi p < 0,05; còn lại ghi "chưa đủ bằng chứng".

| So sánh | Số câu | Cả hai đúng | b | c | Cả hai sai | Chênh EX (điểm %) | p | Kết luận |
|---|---|---|---|---|---|---|---|---|
| Đầy đủ A+B+C+D (20b) vs B1 zero-shot (20b) | – | – | – | – | – | – | – | chưa chạy |
| Đầy đủ A+B+C+D (20b) vs B1 + (A) (20b) | – | – | – | – | – | – | – | chưa chạy |
| Đầy đủ A+B+C+D (20b) vs B3 zero-shot (120b) | – | – | – | – | – | – | – | chưa chạy |
| B1 + (A) (20b) vs B1 zero-shot (20b) | – | – | – | – | – | – | – | chưa chạy |
| A + B (20b) vs B1 + (A) (20b) | – | – | – | – | – | – | – | chưa chạy |
| A + B + C (20b) vs A + B (20b) | – | – | – | – | – | – | – | chưa chạy |
| Đầy đủ A+B+C+D (20b) vs A + B + C (20b) | – | – | – | – | – | – | – | chưa chạy |
| Đầy đủ A+B+C+D (20b) vs B + C + D, không A (20b) | – | – | – | – | – | – | – | chưa chạy |
| Đầy đủ A+B+C+D (120b) vs B3 zero-shot (120b) | 92 | 75 | 17 | 0 | 0 | +18,5 | < 0,0001 | có ý nghĩa |

## T6 – E3: pipeline trên model mạnh (gpt-oss-120b), câu thường (%)

| Cấu hình | lookup | aggregation | multi_hop | path | temporal | **Tổng (92)** | Lượt |
|---|---|---|---|---|---|---|---|
| B3 zero-shot (120b) | 100,0 | 45,0 | 90,0 | 81,2 | 94,7 | **81,5** | 1 |
| Đầy đủ A+B+C+D (120b) | 100,0 | 100,0 | 100,0 | 100,0 | 100,0 | **100,0** | 1 |
| B1 zero-shot (20b) | 82,4 | 45,0 | 60,0 | 31,2 | 68,4 | **57,6** | 1 |
| Đầy đủ A+B+C+D (20b) | – | – | – | – | – | – | chưa chạy |
| Chênh (đầy đủ 120b − B3) | 0,0 | 55,0 | 10,0 | 18,8 | 5,3 | **18,5** | |

## T7 – Phân bố nhãn (lượt 1, mọi câu)

| Cấu hình | correct | wrong_result | empty_result | execution_error | timeout | no_cypher | llm_error | Số câu |
|---|---|---|---|---|---|---|---|---|
| B0 rule-based | 92 | 0 | 0 | 0 | 0 | 0 | 0 | 92 |
| B1 zero-shot (20b) | 53 | 23 | 15 | 0 | 0 | 1 | 0 | 92 |
| B2 LangChain (20b) | 51 | 24 | 17 | 0 | 0 | 0 | 0 | 92 |
| B3 zero-shot (120b) | 75 | 12 | 5 | 0 | 0 | 0 | 0 | 92 |
| A + B (20b) | 90 | 1 | 1 | 0 | 0 | 0 | 0 | 92 |
| Đầy đủ A+B+C+D (120b) | 92 | 0 | 0 | 0 | 0 | 0 | 0 | 92 |
| A + D (20b, chỉ dev) | 87 | 3 | 2 | 0 | 0 | 0 | 0 | 92 |
| Proposed v0 (20b, giữa kỳ) | 91 | 1 | 0 | 0 | 0 | 0 | 0 | 92 |

## Hình

![ex_total.png](ex_total.png)
![latency_vs_ex.png](latency_vs_ex.png)
