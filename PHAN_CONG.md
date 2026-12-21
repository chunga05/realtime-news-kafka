# Phân công công việc

**Quy ước đường dẫn** (viết tắt cho gọn):
- `BE/` = `backend/src/main/java/com/example/news/`
- `CL/` = `client/`

Làm theo đúng thứ tự trong từng bảng. Mỗi task xong thì commit, mở Pull Request vào `main`.

---

## Thành viên A: Kafka và realtime
Nhánh: `feature/kafka-realtime`

| # | Việc cần làm | File |
|---|---|---|
| A1 | Tạo `ArticleEvent.created(...)` (nội dung message gửi lên Kafka) | `BE/dto/ArticleEvent.java` |
| A2 | Tạo topic Kafka | `BE/kafka/KafkaTopicConfig.java` |
| A3 | Producer: gửi message lên Kafka | `BE/kafka/NewsProducer.java` |
| A4 | Consumer: nhận message từ Kafka | `BE/kafka/NewsConsumer.java` |
| A5 | SseHub: quản lý client, phát tin cho tất cả | `BE/sse/SseHub.java` |
| A6 | API `/api/stream` | `BE/controller/StreamController.java` |
| A7 | Gọi Producer khi tạo bài viết (làm **sau khi B xong B3**) | `BE/service/ArticleService.java` (hàm `create`) |
| A8 | Client: luồng nền nhận tin realtime | `CL/realtime.py` |
| A9 | Client: bảng "Tin mới" | `CL/ui/live_panel.py` |
| A10 | Client: ghép cửa sổ chính | `CL/main.py` (làm cuối cùng) |

## Thành viên B: CRUD bài viết
Nhánh: `feature/crud`

| # | Việc cần làm | File |
|---|---|---|
| B1 | Viết getter/setter, `@PrePersist`, `@PreUpdate` cho 3 entity (**làm đầu tiên**, cả nhóm cần) | `BE/model/Author.java`, `Category.java`, `Article.java` |
| B2 | Chuyển entity thành `ArticleResponse` | `BE/dto/ArticleResponse.java` |
| B3 | CRUD bài viết ở tầng service | `BE/service/ArticleService.java` (trừ phần gửi Kafka) |
| B4 | API bài viết | `BE/controller/ArticleController.java` |
| B5 | Trả lỗi dạng `{"message": ...}` | `BE/exception/ApiExceptionHandler.java` |
| B6 | Client: gọi REST API | `CL/api.py` (**cả nhóm cần**, làm sớm) |
| B7 | Client: tab Bài viết | `CL/ui/article_tab.py` |

## Thành viên C: Chuyên mục, Tác giả và báo cáo
Nhánh: `feature/ui-report`

| # | Việc cần làm | File |
|---|---|---|
| C1 | API Chuyên mục | `BE/controller/CategoryController.java` |
| C2 | API Tác giả | `BE/controller/AuthorController.java` |
| C3 | Client: tab dùng chung cho Chuyên mục và Tác giả | `CL/ui/simple_crud_tab.py` |
| C4 | Viết báo cáo (lý thuyết Kafka, Spring Boot, Spring Kafka, thiết kế, các bước gửi/nhận, kết quả) | thư mục `docs/` |
| C5 | Chụp ảnh minh hoạ (nhiều cửa sổ cùng nhận tin), lấy đoạn log Producer/Consumer | `docs/images/` |
| C6 | Cập nhật `README.md` (cách chạy cuối cùng) | `README.md` |

---

## Thứ tự theo tuần

| Giai đoạn | A | B | C |
|---|---|---|---|
| **Tuần 1** | A1 → A6 | B1 → B5 | C1, C2, bắt đầu C4 (phần lý thuyết) |
| **Tuần 2** | A7, A8, A9 | B6, B7 | C3, tiếp tục C4 |
| **Tuần 3** | A10, test Kafka | hỗ trợ sửa lỗi | C5, C6, hoàn thiện báo cáo |

## Điểm cần phối hợp
- **B1 phải xong và merge trước** vì mọi người đều dùng entity.
- **B6 (`api.py`) cũng cần merge sớm** vì cả A và C đều gọi nó.
- `ArticleService.create` có hai người cùng sửa: B viết phần lưu DB trước, rồi A chỉ thêm một dòng gọi Producer.
- Báo cáo mục Kafka (C4): C hỏi A để xác nhận nội dung. Cả ba nên đọc hiểu luồng Kafka để trả lời khi bảo vệ.
