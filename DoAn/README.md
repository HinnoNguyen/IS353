# Đồ án A.22 – Building a Simple Graph-Based Question Answering Tool

Nhóm 13 · IS353.R11 · GVHD: ThS. Trần Hưng Nghiệp

Công cụ hỏi đáp trên đồ thị mạng xã hội **LDBC SNB (SF0.1)** lưu trong **Neo4j**. Câu hỏi tiếng Anh được LLM mã nguồn mở (gpt-oss, gọi qua Groq) chuyển thành truy vấn **Cypher**, chạy trên đồ thị và trả lời bằng văn bản. Bài toán được đánh giá như Text-to-Cypher theo execution accuracy (EX): so kết quả truy vấn sinh ra với kết quả của Cypher chuẩn (gold).

- Đề xuất: [proposal v3](docs/SNA-Group13-A.22-GraphQA-Proposal-v3.docx)
- Kết quả cuối kỳ trên tập test2: [results/final/RESULTS.md](results/final/RESULTS.md)
- Sự cố lộ test2 và cách xử lý: [results/audit/su_co_test2.md](results/audit/su_co_test2.md)
- Tiến độ cuối kỳ: [docs/TIEN_DO_CUOI_KY.md](docs/TIEN_DO_CUOI_KY.md)

## Các cấu hình được đánh giá

| Cấu hình | Module (`--baseline`) | Model (`--model`) | Mô tả |
|---|---|---|---|
| B0 | `b0_rulebased` | – | Luật viết tay trên dev, không dùng LLM |
| B1 | `b1_zeroshot` | `openai/gpt-oss-20b` | Zero-shot: schema cơ bản + câu hỏi |
| B2 | `b2_langchain` | `openai/gpt-oss-20b` | `GraphCypherQAChain` của LangChain |
| B3 | `b1_zeroshot` | `openai/gpt-oss-120b` | Như B1, model mạnh hơn cùng họ |
| B1 + (A) | `proposed_a` | `openai/gpt-oss-20b` | B1 + schema chi tiết |
| A + B | `proposed_ab` | `openai/gpt-oss-20b` | + liên kết thực thể |
| A + B + C | `proposed_abc` | `openai/gpt-oss-20b` | + ví dụ few-shot |
| Đầy đủ | `proposed` | `openai/gpt-oss-20b` và `openai/gpt-oss-120b` | A + B + C + D |
| Không A | `proposed_no_a` | `openai/gpt-oss-20b` | B + C + D |

Các thành phần của pipeline đề xuất (`eval/proposed/`):

- **(A)** `schema_a.py`: schema kèm các quy ước của đồ thị rút ra từ lỗi trên dev: KNOWS lưu một chiều nên phải khớp không chiều, tên thực thể dùng dấu `_` thay khoảng trắng, cách lấy năm/tháng/quý của thuộc tính ngày, ý nghĩa của các `creationDate`.
- **(B)** `entity_link.py`: tìm thực thể nhắc trong câu hỏi bằng full-text index của Neo4j, đưa tên và nhãn đúng vào prompt.
- **(C)** `fewshot_c.py`: chọn 3 ví dụ gần nhất từ tập dev bằng BM25.
- **(D)** `repair_d.py`: chạy thử Cypher, sửa khi lỗi hoặc khi kết quả rỗng/0 đáng ngờ (tối đa 2 lần); giữ nguyên rỗng/0 nếu truy vấn đúng. `answer()` viết câu trả lời từ kết quả.

Groq đã gỡ `llama-3.1-8b-instant` và `llama-3.3-70b-versatile` từ 16/08/2026, nên B1 dùng `openai/gpt-oss-20b` (model yếu) và B3 dùng `openai/gpt-oss-120b` (model mạnh, cùng họ).

## Cấu trúc thư mục

```text
DoAn/
├── app/
│   └── streamlit_app.py      # demo: hỏi một câu, xem từng bước của pipeline
├── scripts/
│   ├── download_data.py      # tải và giải nén LDBC SNB SF0.1 vào data/
│   ├── load_ldbc.py          # nạp CSV vào Neo4j
│   ├── stats.py              # thống kê đồ thị -> results/graph_stats.md
│   ├── create_fulltext_index.py  # full-text index cho (B)
│   └── run_test2.py          # chạy các lượt test2, tự đổi key Groq, ghi nguồn gốc lượt chạy
├── eval/
│   ├── QA_GUIDELINE.md       # quy ước xây bộ câu hỏi
│   ├── templates/            # template câu hỏi của dev và test cũ
│   ├── templates_test2/      # template của test2 (Hương)
│   ├── generate_questions.py # sinh câu hỏi từ templates/
│   ├── split_dev_test.py     # chia dev/test cũ theo template, hàm băm bộ câu hỏi   [đã khóa]
│   ├── make_dev_zero.py      # sinh dev_zero (20 câu đáp án rỗng/0)
│   ├── build_test2.py        # sinh test2 từ templates_test2/
│   ├── cross_check.py        # kiểm tra chéo bộ câu hỏi
│   ├── questions/            # dev, dev_zero, dev_para, test (cũ), test2, split_info.json
│   ├── baselines/            # oracle, B0, B1/B3, B2, các cấu hình proposed_*           [đã khóa]
│   ├── proposed/             # (A), (B), (C), (D) và phần dùng chung                     [đã khóa]
│   ├── audit/                # kiểm tra benchmark: rò rỉ, độ khó, độ mơ hồ, sửa nhầm của (D)
│   ├── pilot_text2cypher.py  # hàm chấm judge (và thử B1 ban đầu)                        [đã khóa]
│   ├── llm.py                # gọi LLM qua Groq, ghi nhật ký                              [đã khóa]
│   ├── run_eval.py           # sinh Cypher -> chạy trên Neo4j -> chấm -> results/runs/   [đã khóa]
│   ├── summarize.py          # gói kết quả giữa kỳ -> results/midterm/
│   └── summarize_final.py    # bảng kết quả cuối kỳ -> results/final/
├── tests/                    # unit test (pytest)
├── results/
│   ├── graph_stats.md        # thống kê đồ thị
│   ├── runs/<split>/         # kết quả từng lượt chạy (dev, dev_zero, dev_para, test, test2)
│   ├── final/                # bảng và hình cuối kỳ (test2)
│   ├── final_dev/            # cùng script, chạy trên dev
│   ├── midterm/              # gói kết quả giữa kỳ
│   ├── audit/                # sự cố test2, nguồn gốc lượt chạy, báo cáo xây test2, kiểm tra rò rỉ
│   └── cache/                # cache Cypher và nhật ký gọi Groq (không commit)
├── docs/                     # proposal, tiến độ, hướng dẫn kiểm tra chéo
├── requirements.txt          # thư viện cần cài
├── requirements-lock.txt     # phiên bản chính xác của môi trường đã chạy test2
└── .env.example              # mẫu biến môi trường (copy thành .env)
```

`[đã khóa]`: code pipeline ở tag `freeze-cuoi-ky`, không sửa sau tag (xem mục 3).
Không đưa lên git: `data/` (dữ liệu LDBC), `.env` (key), `results/cache/`, `private/`.

## 1. Cài đặt

Các lệnh dưới chạy trong thư mục `DoAn/`.

**1.1. Python** (đã dùng Python 3.12.3)

```powershell
python -m venv .venv
.venv\Scripts\activate             # Linux/macOS: source .venv/bin/activate
pip install -r requirements.txt    # hoặc requirements-lock.txt để cài đúng phiên bản đã chạy test2
```

**1.2. Neo4j bằng Docker.** Dùng đúng phiên bản `5.26.31-community`; các lượt chạy ghi phiên bản này trong `meta`.

```bash
docker run -d --name graphqa-neo4j -p 7474:7474 -p 7687:7687 \
  -e NEO4J_AUTH=neo4j/graphqa123 -v graphqa-neo4j-data:/data neo4j:5.26.31-community
```

Lần sau chỉ cần `docker start graphqa-neo4j`. Mật khẩu `graphqa123` chỉ là mặc định cho máy cá nhân; đổi được qua `NEO4J_PASSWORD` trong `.env`. Xem đồ thị ở <http://localhost:7474> (user `neo4j`).

**1.3. Tải dữ liệu**

```bash
python scripts/download_data.py
```

Script tải file `social_network-sf0.1-CsvComposite-LongDateFormatter.tar.zst` (khoảng 89 MB sau giải nén) từ trang LDBC và giải nén vào `data/`. Tải tay: vào <https://ldbcouncil.org/benchmarks/snb/datasets/>, mục *SNB Interactive v1 → Initial datasets*, ô hàng `CsvComposite & LongDateFormatter`, cột `0.1`, rồi giải nén để có `data/social_network-sf0.1-CsvComposite-LongDateFormatter/{static,dynamic}/*.csv`.

**1.4. Nạp dữ liệu, kiểm tra, tạo index** (khoảng 1–2 phút)

```bash
python scripts/load_ldbc.py
python scripts/stats.py                   # phải ra 327.588 node và 1.477.965 cạnh
python scripts/create_fulltext_index.py   # full-text index cho (B), chạy một lần
```

**1.5. Biến môi trường**

```powershell
copy .env.example .env     # rồi điền GROQ_API_KEY
```

Key Groq tạo ở <https://console.groq.com/keys>. Chỉ cần key khi chạy cấu hình có LLM và demo; tái lập bảng, oracle và B0 không cần.

## 2. Tái lập bảng kết quả (không cần API, không cần Neo4j)

```bash
python eval/summarize_final.py                # test2 -> results/final/RESULTS.md và hình
python eval/summarize_final.py --split dev    # thử trên dev -> results/final_dev/
```

Script chỉ đọc các file đã commit:

- `results/runs/test2/*.json`: kết quả từng lượt (bỏ oracle);
- `results/final/misrepair_*.json`: tỉ lệ sửa nhầm của (D), sinh bởi `eval/audit/misrepair.py` (lệnh này cần Neo4j);
- `results/final/e4_cau_sai.csv`: nhãn nguyên nhân lỗi (E4).

Bảng trong `RESULTS.md`: T1 EX trên câu thường, T2 câu rỗng/0 và sửa nhầm, T3 chi phí, T4 bậc thang (E2), T5 kiểm định McNemar, T6 pipeline trên 120b (E3), T7 phân bố nhãn, T8 test cũ so với test2, E4. Hình: `ex_total.png`, `ladder.png`, `latency_vs_ex.png`. Phần đầu `RESULTS.md` ghi mã băm bộ câu hỏi, tag, nguồn gốc từng lượt, model, phiên bản thư viện, ngày chạy.

Tỉ lệ sửa nhầm (cần Neo4j), ví dụ cho pipeline đầy đủ trên 20b:

```bash
python eval/audit/misrepair.py results/runs/test2/proposed__openai-gpt-oss-20b__run1.json results/runs/test2/proposed__openai-gpt-oss-20b__run2.json results/runs/test2/proposed__openai-gpt-oss-20b__run3.json --json results/final/misrepair_proposed_20b.json
```

Gói kết quả giữa kỳ: `python eval/summarize.py --split test` -> `results/midterm/`.

## 3. Kiểm tra tính toàn vẹn

```bash
python -m pytest -q                                            # 85 passed, 2 xfailed
python eval/run_eval.py --baseline oracle --split dev          # 92/92 correct
python eval/run_eval.py --baseline oracle --split dev_zero     # 20/20 correct
python eval/run_eval.py --baseline oracle --split test2        # 175/175 correct
```

Oracle trả về đúng Cypher gold, nên phải đúng 100%; kết quả khác là lỗi khung chấm hoặc dữ liệu. Lệnh ghi đè file `results/runs/<split>/oracle__none__run1.json` đã commit (chỉ khác giờ chạy); `git checkout -- results/runs` để bỏ thay đổi.

**Mã băm test2.** Phải trùng `test2.sha256` trong `eval/questions/split_info.json` và `questions_sha256` trong mọi file kết quả test2:

```bash
python -c "import json,sys; sys.path.insert(0,'eval'); from split_dev_test import canonical_hash; print(canonical_hash(json.load(open('eval/questions/test2.json',encoding='utf-8'))))"
# 46780d6aabb01eddbd4d9666385097d3ca6b5ffff89429659f4b7dff575becf1
```

**Tag khóa pipeline.** Code pipeline được khóa ở tag `freeze-cuoi-ky` trước khi công bố test2:

```bash
git rev-parse "freeze-cuoi-ky^{commit}"    # 253b7efb23ad61f2100ba415c074d23e7d1703a4
git diff --stat freeze-cuoi-ky -- eval/baselines eval/proposed eval/pilot_text2cypher.py eval/run_eval.py eval/llm.py eval/split_dev_test.py
# không in gì = code pipeline giống tag
```

**Nguồn gốc lượt chạy.** `run_eval.py` ở tag không ghi commit vào `meta` (chỉ các cấu hình `proposed*` có `meta.commit`, do `eval/baselines/proposed.py` tự ghi). `results/audit/test2_provenance.json` ghi cho từng file kết quả test2: mã băm của file (cả mã băm sau khi đổi CRLF thành LF, nên kiểm được trên mọi hệ điều hành), commit của bản checkout đã chạy, code pipeline giống tag, `eval/` không có thay đổi chưa commit. `summarize_final.py` đối chiếu lại và in kết quả ở phần đầu `RESULTS.md`.

## 4. Chạy lại thí nghiệm trên test2 (cần key Groq)

Cần Neo4j đang chạy (đã nạp dữ liệu, đã tạo index) và `GROQ_API_KEY` trong `.env`. Lệnh chung:

```bash
python eval/run_eval.py --baseline <module> --model <model> --split test2 --run <1|2|3> --interleave
```

| # | Cấu hình | `--baseline` | `--model` | Số lượt |
|---|---|---|---|---|
| 1 | B0 | `b0_rulebased` | (bỏ `--model`) | 1 |
| 2 | B1 | `b1_zeroshot` | `openai/gpt-oss-20b` | 3 |
| 3 | B2 | `b2_langchain` | `openai/gpt-oss-20b` | 3 |
| 4 | B3 | `b1_zeroshot` | `openai/gpt-oss-120b` | 3 |
| 5 | B1 + (A) | `proposed_a` | `openai/gpt-oss-20b` | 3 |
| 6 | Đầy đủ | `proposed` | `openai/gpt-oss-20b` | 3 |
| 7 | A + B | `proposed_ab` | `openai/gpt-oss-20b` | 3 |
| 8 | A + B + C | `proposed_abc` | `openai/gpt-oss-20b` | 3 |
| 9 | Đầy đủ trên 120b (E3) | `proposed` | `openai/gpt-oss-120b` | 3 |
| 10 | Không A | `proposed_no_a` | `openai/gpt-oss-20b` | 1 |

- Temperature 0, timeout 30 s mỗi truy vấn, Neo4j ở chế độ chỉ đọc. Nhãn chấm: `correct`, `wrong_result`, `empty_result`, `execution_error`, `timeout`, `no_cypher`, `llm_error`.
- Kết quả: `results/runs/test2/<baseline>__<model>__run<k>.json` (`meta`: model, giờ chạy, mã băm bộ câu hỏi, mã băm schema, phiên bản thư viện, phiên bản Neo4j; từng câu: Cypher, nhãn, kết quả, thời gian).
- Cypher được cache sau từng câu ở `results/cache/`. Bị dừng giữa chừng (hết hạn mức ngày, mất mạng) thì chạy lại đúng lệnh cũ là làm tiếp. Muốn chạy lại từ đầu thì xóa file cache tương ứng.
- `--limit N` chạy thử N câu đầu, không ghi kết quả.

**Chạy tự động.** `scripts/run_test2.py` chạy mọi lượt theo thứ tự ưu tiên (lượt 1 của mọi cấu hình trước, rồi lượt 2, 3), hai hàng đợi song song cho 20b và 120b. Khi một key hết hạn mức ngày, script chuyển sang key khác. Key lấy từ `GROQ_API_KEY` trong `.env` và từ `private/groq_keys.txt` (mỗi dòng `tên=gsk_...`; thư mục `private/` không được commit). Sau mỗi lượt, script kiểm tra đủ 175 câu, không có `llm_error`, mã băm khớp, rồi ghi nguồn gốc vào `results/audit/test2_provenance.json`.

```bash
python scripts/run_test2.py            # chạy
python scripts/run_test2.py --status   # lượt nào xong, key nào có, token đã dùng theo ngày
```

**Hạn mức Groq.** Gói miễn phí giới hạn theo **tài khoản** và theo **từng model**. Theo trang hạn mức của Groq ngày 12/12/2026: 30 yêu cầu/phút, 1.000 yêu cầu/ngày, 8.000 token/phút, 200.000 token/ngày; token của phần prompt được cache không bị tính. Đo trên test2 (175 câu, lượt 1): B1 (gpt-oss-20b) dùng khoảng 128 nghìn token tính hạn mức, B3 (gpt-oss-120b) khoảng 138 nghìn. Các cấu hình pipeline dài prompt hơn và (D) gọi thêm LLM, nên một lượt có thể cần hơn hạn mức một ngày của một tài khoản. Xem số đo bằng `python scripts/run_test2.py --status`.

## 5. Demo

```bash
streamlit run app/streamlit_app.py
```

Cần Neo4j đang chạy và `GROQ_API_KEY` trong `.env`. Giao diện cho chọn cấu hình (pipeline đầy đủ 20b, B1 + (A) 20b, B1 20b, B3 120b), nhập câu hỏi hoặc chọn câu mẫu (lấy từ dev và dev_para, không lấy từ test2), rồi hiện từng bước: gợi ý thực thể (B) và ví dụ (C), Cypher trước và sau khi sửa (D), bảng kết quả từ Neo4j, câu trả lời, thời gian và số lần gọi LLM. Thiếu key hoặc Neo4j chưa chạy thì giao diện báo lỗi thay vì dừng.

## 6. Bộ câu hỏi

| Tập | Số câu | Dùng để |
|---|---|---|
| `dev.json` | 92 | Viết luật B0, chỉnh prompt, lấy ví dụ few-shot cho (C) |
| `dev_zero.json` | 20 | Câu dev có đáp án rỗng/0, để chỉnh (D) |
| `dev_para.json` | 40 | Câu dev diễn đạt lại, kiểm tra độ bền với cách hỏi |
| `test.json` | 150 | Test giữa kỳ; không còn độc lập nên cuối kỳ chỉ dùng để chẩn đoán |
| `test2.json` | 175 | Test cuối kỳ: 150 câu thường + 25 câu đáp án rỗng/0, 25 template, 35 câu mỗi loại |

Câu hỏi sinh từ template (`eval/templates/`, `eval/templates_test2/`), 5 loại: lookup, aggregation, multi_hop, path, temporal. Quy ước viết câu hỏi và Cypher gold: [eval/QA_GUIDELINE.md](eval/QA_GUIDELINE.md). Các lệnh sinh lại (seed cố định, ra đúng bộ cũ):

```bash
python eval/generate_questions.py     # câu hỏi theo loại từ eval/templates/
python eval/split_dev_test.py         # chia dev/test cũ theo template
python eval/make_dev_zero.py          # dev_zero
python eval/build_test2.py            # test2 -> private/test2/test2.json (so mã băm với bản đã commit)
```

Test2 do Hương xây bằng template riêng. Trước khi công bố đã kiểm tra: đủ 175 câu, 35 câu mỗi loại, không trùng id hay câu hỏi với các tập cũ, không có thực thể nào của test2 xuất hiện trong prompt đã khóa (`eval/audit/leak_values.py`; chỉ trùng năm 2011 trong quy ước của `proposed_v0`, cấu hình giữa kỳ không chạy trên test2, và từ "the"), oracle đúng 175/175. Bản nháp test2 từng bị đẩy công khai lên repo từ 24/11 đến 12/12; cách xử lý và giới hạn ghi trong [results/audit/su_co_test2.md](results/audit/su_co_test2.md).

## Số liệu đồ thị (LDBC SNB SF0.1)

| | Số lượng |
|---|---|
| Node / cạnh | 327.588 / 1.477.965 |
| Person / KNOWS | 1.528 / 14.073 |
| Post / Comment | 135.701 / 151.043 |
| Loại node / kiểu quan hệ | 8 / 15 |

Lưu ý khi viết Cypher: mỗi cặp bạn bè chỉ lưu **một cạnh KNOWS theo một chiều**, nên luôn viết `-[:KNOWS]-` (không chiều). Xem thêm [eval/QA_GUIDELINE.md](eval/QA_GUIDELINE.md).
