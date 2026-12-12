# Kết quả cuối kỳ – tập `dev_para`

Sinh tự động bởi `eval/summarize_final.py` từ các file trong `results/runs/dev_para/`; không sửa tay. Số liệu chỉ lấy từ các file đó.

## Thông tin chung

- Mã băm câu hỏi trong các lượt: `049210ce2bafc49f0575f9a6b8da7248af02c2acd77a0accfb4a6baf484dfb5f` (3 lượt)
- Tag `freeze-cuoi-ky`: commit `253b7efb23ad61f2100ba415c074d23e7d1703a4`
- Nguồn gốc lượt chạy: `run_eval.py` ở tag không ghi commit vào `meta`; không có `results/audit/dev_para_provenance.json`.
- Model: `none`, `openai/gpt-oss-20b`
- Temperature 0, timeout 30 s, Neo4j chỉ đọc (xem `meta` của từng file).

Phiên bản thư viện ghi trong các lượt:

- 3 lượt: groq 1.7.0, neo4j 6.4.1, python 3.13.7, python-dotenv 1.2.4

<details><summary>Ngày chạy của từng lượt</summary>

| Cấu hình | Lượt | File | Gọi LLM từ | đến | Số câu |
|---|---|---|---|---|---|
| B0 rule-based | 1 | `b0_rulebased__none__run1.json` | 2026-10-30T14:15 | 2026-10-30T14:15 | 40 |
| B1 zero-shot (20b) | 1 | `b1_zeroshot__openai-gpt-oss-20b__run1.json` | 2026-10-29T21:22 | 2026-10-29T21:26 | 40 |
| Proposed v0 (20b, giữa kỳ) | 1 | `proposed_v0__openai-gpt-oss-20b__run1.json` | 2026-10-29T21:26 | 2026-10-29T21:33 | 40 |

</details>

## T1 – EX trên câu thường (%)

Câu thường = mọi câu trừ subset `zero` (40 câu). Ô = trung bình ± độ lệch chuẩn qua các lượt.

| Cấu hình | lookup (8) | aggregation (8) | multi_hop (8) | path (8) | temporal (8) | **Tổng (40)** | Lượt |
|---|---|---|---|---|---|---|---|
| B0 rule-based | 0,0 | 12,5 | 0,0 | 0,0 | 0,0 | **2,5** | 1 |
| B1 zero-shot (20b) | 87,5 | 37,5 | 37,5 | 25,0 | 37,5 | **45,0** | 1 |
| Proposed v0 (20b, giữa kỳ) | 100,0 | 87,5 | 100,0 | 100,0 | 87,5 | **95,0** | 1 |

## T2 – Câu có đáp án rỗng/0 và tỉ lệ sửa nhầm của (D)

Tập này không có câu subset `zero`.

## T3 – Chi phí

Độ trễ = thời gian sinh Cypher mỗi câu (`seconds`, gồm cả vòng sửa của (D) và thời gian chờ giới hạn theo phút của Groq khi bị 429), trên mọi câu và mọi lượt. Số lần gọi LLM lấy từ `info.llm_calls`; B1, B3 và B2 gọi đúng 1 lần mỗi câu (B2 chỉ gọi chuỗi sinh Cypher của GraphCypherQAChain), B0 không gọi.

| Cấu hình | Độ trễ TB (s) | Trung vị (s) | Gọi LLM TB/câu | Số câu × lượt |
|---|---|---|---|---|
| B0 rule-based | 0,0 | 0,0 | 0 | 40 |
| B1 zero-shot (20b) | 6,1 | 7,0 | 1 | 40 |
| Proposed v0 (20b, giữa kỳ) | 10,3 | 9,4 | 1,15 | 40 |

## T4 – Bậc thang (E2): thêm từng thành phần trên gpt-oss-20b (%)

Chưa đủ lượt chung cho mọi bậc (thiếu: B1 + (A) (20b), A + B (20b), A + B + C (20b), Đầy đủ A+B+C+D (20b)).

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
| Đầy đủ A+B+C+D (120b) vs B3 zero-shot (120b) | – | – | – | – | – | – | – | chưa chạy |

## T6 – E3: pipeline trên model mạnh (gpt-oss-120b), câu thường (%)

| Cấu hình | lookup | aggregation | multi_hop | path | temporal | **Tổng (40)** | Lượt |
|---|---|---|---|---|---|---|---|
| B3 zero-shot (120b) | – | – | – | – | – | – | chưa chạy |
| Đầy đủ A+B+C+D (120b) | – | – | – | – | – | – | chưa chạy |
| B1 zero-shot (20b) | 87,5 | 37,5 | 37,5 | 25,0 | 37,5 | **45,0** | 1 |
| Đầy đủ A+B+C+D (20b) | – | – | – | – | – | – | chưa chạy |

## T7 – Phân bố nhãn (lượt 1, mọi câu)

| Cấu hình | correct | wrong_result | empty_result | execution_error | timeout | no_cypher | llm_error | Số câu |
|---|---|---|---|---|---|---|---|---|
| B0 rule-based | 1 | 0 | 0 | 0 | 0 | 39 | 0 | 40 |
| B1 zero-shot (20b) | 18 | 15 | 7 | 0 | 0 | 0 | 0 | 40 |
| Proposed v0 (20b, giữa kỳ) | 38 | 2 | 0 | 0 | 0 | 0 | 0 | 40 |

## Hình

![ex_total.png](ex_total.png)
![latency_vs_ex.png](latency_vs_ex.png)
