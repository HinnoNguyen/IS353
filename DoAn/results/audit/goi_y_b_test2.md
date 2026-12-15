# Kiểm tra gợi ý (B) trên test2

Tạo bởi `eval/audit/check_hints.py`. Gợi ý (B) của từng câu được tính lại trên một kết nối Neo4j mới rồi so với gợi ý đã đưa vào prompt ở từng lượt có (B). Khác nhau nghĩa là lượt đó có thể đã mất gợi ý vì lỗi kết nối (code (B) bỏ qua lỗi Neo4j).

Số câu: 175; 6 câu không có gợi ý nào khi tính lại.

| Lượt | Câu so được | llm_error (bỏ qua) | Gợi ý khác bản tính lại |
|---|---|---|---|
| `proposed__openai-gpt-oss-120b__run1.json` | 175 | 0 | không có |
| `proposed__openai-gpt-oss-120b__run2.json` | 175 | 0 | không có |
| `proposed__openai-gpt-oss-120b__run3.json` | 175 | 0 | không có |
| `proposed__openai-gpt-oss-20b__run1.json` | 175 | 0 | không có |
| `proposed__openai-gpt-oss-20b__run2.json` | 175 | 0 | không có |
| `proposed__openai-gpt-oss-20b__run3.json` | 175 | 0 | không có |
| `proposed_ab__openai-gpt-oss-20b__run1.json` | 175 | 0 | không có |
| `proposed_ab__openai-gpt-oss-20b__run2.json` | 175 | 0 | không có |
| `proposed_ab__openai-gpt-oss-20b__run3.json` | 175 | 0 | không có |
| `proposed_abc__openai-gpt-oss-20b__run1.json` | 175 | 0 | không có |
| `proposed_abc__openai-gpt-oss-20b__run2.json` | 175 | 0 | không có |
| `proposed_abc__openai-gpt-oss-20b__run3.json` | 175 | 0 | không có |
| `proposed_no_a__openai-gpt-oss-20b__run1.json` | 175 | 0 | không có |

Mọi lượt có (B) đều nhận đúng gợi ý như bản tính lại: không câu nào mất gợi ý vì lỗi kết nối.
