# Kiểm tra demo Streamlit (12/12/2026)

Theo mục 8.3 của kế hoạch cuối kỳ. Demo: `app/streamlit_app.py`, model `openai/gpt-oss-20b` trên Groq, Neo4j 5.26.31
với LDBC SF0.1. Các câu được chạy qua `streamlit.testing.v1.AppTest`: giao diện chạy thật nhưng không cần mở trình duyệt.
Kết quả đầy đủ (Cypher, bảng kết quả, câu trả lời, thời gian) ở `kiem_tra_demo.json`. Chạy lại bằng
`python scripts/check_demo.py` (khoảng 18 lần gọi Groq) hoặc `python scripts/check_demo.py --errors-only` (không gọi Groq).

9 câu dưới đây chạy lúc 20:30–20:32 bằng một key Groq mượn, vì key trong `.env` đã hết hạn mức ngày.

## 1. Năm câu mẫu, pipeline đầy đủ A+B+C+D

Mỗi loại một câu, lấy từ ô "Câu hỏi mẫu" của demo (câu đầu tiên của mỗi loại trong dev). Cột "Đúng" so với `answer_preview`
của câu đó trong `eval/questions/dev.json`.

| Câu (dev) | Cypher cuối (tóm tắt) | Kết quả | Câu trả lời | Đúng | Sinh Cypher | Gọi LLM |
|---|---|---|---|---|---|---|
| LK-03-02: What university does John Ahmad attend? | `(:Person {firstName:'John', lastName:'Ahmad'})-[:STUDY_AT]->(u:University)` | Rawalpindi_Medical_College | John Ahmad attends Rawalpindi Medical College. | ✅ | 3,3 s | 2 |
| AG-01-01: How many people live in Hong Kong? | `…-[:IS_PART_OF]->(:Country {name:'Hong_Kong'})`, `count(DISTINCT p)` | 2 | There are two people who live in Hong Kong. | ✅ | 3,9 s | 2 |
| MH-01-01: Which country does Wilson Agudelo live in? | `Person → City → Country` | Colombia | Wilson Agudelo lives in Colombia. | ✅ | 6,3 s | 2 |
| PA-01-01: What is the length of the shortest friendship path between Ayesha Butt and Hồ Chí Loan? | `shortestPath((a)-[:KNOWS*]-(b))`, tên `firstName:'Hồ Chí', lastName:'Loan'` | 3 | The shortest friendship path between Ayesha Butt and Hồ Chí Loan has a length of 3. | ✅ | 1,3 s | 2 |
| TM-02-01: How many people joined the network in March 2011? | `p.creationDate.year = 2011 AND p.creationDate.month = 3` | 51 | There were 51 people who joined the network in March 2011. | ✅ | 2,3 s | 2 |

Ở cả 5 câu, (D) chạy thử truy vấn và không thấy vấn đề nên không sửa. Mỗi câu gọi LLM 2 lần: 1 lần sinh Cypher,
1 lần viết câu trả lời.

## 2. Ba câu tự đặt

| Câu | Diễn biến | Câu trả lời | Đúng | Sinh Cypher | Gọi LLM |
|---|---|---|---|---|---|
| Which city does Bang Pham Ba live in? (người không có trong đồ thị) | (B) không tìm thấy thực thể. Cypher tìm `Person {firstName:'Bang', lastName:'Pham Ba'}` ra 0 dòng. (D) đánh dấu "kết quả rỗng (đáng ngờ)", viết lại nhưng vẫn rỗng nên giữ truy vấn cũ. Giao diện hiện cảnh báo vàng. | No matching result was found in the graph for this question. (câu cố định, không gọi LLM) | ✅ | 30,8 s (gồm thời gian chờ hạn mức phút) | 2 |
| How many people live in Vietnam? | (B) gợi ý `Country: name='Vietnam'` và `Tag: name='Vietnam'`. Cypher đếm người qua `City → Country`. | There are 45 people who live in Vietnam. | ✅ | 7,4 s | 2 |
| Who are the friends of Hồ Chí Loan? | Cypher dùng `KNOWS` không chiều, ra 5 dòng. | The friends of Hồ Chí Loan are Jie Zhang, Hao Li, K. Bose, Bing Zheng, and Zheng Li. | ✅ | 12,7 s | 2 |

Đáp án của ba câu được kiểm bằng truy vấn viết tay chạy trực tiếp trên Neo4j:
- Không có `Person` nào tên "Bang Pham Ba". Người duy nhất có "Bang" trong tên là "Bangguo Hu".
- Có 45 người sống ở Vietnam.
- Hồ Chí Loan có đúng 5 người bạn, trùng với 5 tên trong câu trả lời.

## 3. So sánh với B1 (dùng trong video demo)

B1 zero-shot (20b), câu "How many people live in Hong Kong?": Cypher tìm `City {name: 'Hong Kong'}`, ra 0, câu trả lời
"There are none." Câu trả lời này sai. Trong LDBC, Hong Kong là một `Country` và tên viết `Hong_Kong`. Pipeline đầy đủ
trả lời đúng là 2 nhờ gợi ý của (B) (mục 1).

## 4. Trường hợp lỗi

| Ca | Cách tạo | Giao diện báo | Treo / exception |
|---|---|---|---|
| Thiếu key | `GROQ_API_KEY` rỗng | "Thiếu GROQ_API_KEY: điền key vào DoAn/.env (xem .env.example) rồi chạy lại demo." | Không |
| Neo4j không chạy | `NEO4J_URI=bolt://localhost:7699` (cổng không có Neo4j) | "Không kết nối được Neo4j ở bolt://localhost:7699: chạy `docker start graphqa-neo4j` rồi bấm Hỏi lại." | Không |

Nhóm không tắt hẳn container để thử ca Neo4j, vì container đang phục vụ các lượt chạy test2. Hai ca lỗi đều báo trước khi
gọi LLM.

## 5. Ghi chú

- 5 câu mẫu không phải chờ hạn mức: mỗi câu mất 2,1–9,7 giây từ lúc bấm "Hỏi" đến khi có câu trả lời (`wall_s` trong
  file JSON). Vì 9 câu được hỏi liên tục, 4 câu sau bị giới hạn 8.000 token mỗi phút của Groq và phải chờ thêm 1–12 giây
  mỗi lần. Câu lâu nhất mất 31,2 giây.
- LLM không hoàn toàn tất định dù temperature bằng 0. Vài phút sau, khi chụp ảnh cho báo cáo, câu "Bang Pham Ba" sinh một
  Cypher khác (ghép `firstName + ' ' + lastName`). Lần này (D) chọn "xem lại và giữ nguyên". Câu trả lời cuối vẫn như trên.
- `requirements.txt` đã ghim `streamlit==1.68.0`.
- Streamlit in cảnh báo `use_container_width` đã lỗi thời. Đã đổi sang `width="stretch"` trong `st.dataframe` (sau khi
  chạy 9 câu trên; đã thử lại riêng lệnh `st.dataframe` này, không còn cảnh báo).
