# Đọc mù test2: không thực hiện

Ghi ngày 12/12/2026 (Bằng).

## Quyết định

Kế hoạch ban đầu (T63, 23–25/11) là nhờ 2 người đọc mù test2 trước khi công bố. Người đọc chỉ nhận câu hỏi, không có
gold, và viết một dòng "câu này hỏi tìm gì" cho mỗi câu. Câu nào bị hiểu khác ý gold thì viết lại. Bước này **không
được thực hiện**.

Lý do:

- Ân và Vũ là thành viên phát triển pipeline. Sau sự cố lộ test2 (`su_co_test2.md`), nhóm định thay họ bằng người ngoài
  nhóm.
- Ngày 12/12, chỉ còn 15 ngày đến hạn nộp (27/12), và việc chạy test2 bị giới hạn bởi hạn mức Groq.
- Nhóm quyết định công bố test2 ngay sau tag `freeze-cuoi-ky` và bắt đầu chạy, không chờ đọc mù.

Không có câu nào trong test2 bị viết lại. Bản công bố trùng mã băm với bản Hương xây ngày 24/11.

## Những kiểm tra đã có thay cho đọc mù

Các kiểm tra này giảm khả năng câu hỏi mơ hồ, nhưng không thay được người đọc độc lập:

- **Quy tắc viết câu** (`results/audit/test2_bao_cao_huong.md`): Hương viết theo `QA_GUIDELINE.md` và danh sách lỗi
  ngôn ngữ của template cũ (`docs/DANH_SACH_LOI_NGON_NGU_TEMPLATES_GUI_HUONG.md`). Câu hỏi nói rõ "posts (not counting
  comments)", "friendship links" và có tính chính người được hỏi hay không.
- **Bộ lọc tự động** trong `eval/build_test2.py`. Một câu bị loại khi:
  - đồng hạng ở vị trí đầu với câu hỏi "most";
  - đáp án quá 20 dòng, hoặc có dòng trùng nhau;
  - người được hỏi trùng họ tên với người khác;
  - gold chạy quá 10 giây.
- **Đường đi ngắn nhất:** PA-11 chỉ giữ cặp người có duy nhất một đường ngắn nhất.
- **Gold chạy đúng:** oracle test2 đạt 175/175.

## Ảnh hưởng và cách ghi trong báo cáo

- **Threats to validity:** có thể còn câu hỏi có nhiều cách hiểu hợp lý mà chưa phát hiện. Một số câu sai của các cấu
  hình có thể do câu hỏi mơ hồ, không phải do model. Vì vậy EX trên test2 có thể thấp hơn thực tế ở mọi cấu hình như
  nhau.
- **E4 (gán nhãn tay các câu sai):** câu nào là `mo_ho` hoặc `gold_sai` được đếm và nêu trong báo cáo. Test2 **không**
  được sửa sau khi đã thấy kết quả chạy (quy tắc 2 của kế hoạch cuối kỳ).
