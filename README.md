# Hệ thống quản lý tin tức và thông báo thời gian thực
Spring Boot + Spring Kafka (backend) và Tkinter (client). Giai đoạn 1 đã hoàn thiện nền tảng CRUD bài viết, dữ liệu mẫu và README mô tả trạng thái thực tế.

## Kiến trúc
```
Tkinter --REST--> Spring Boot --JPA--> H2
                     | Producer (KafkaTemplate)
                     v
              Kafka topic "news.article.events"
                     | Consumer (@KafkaListener)
                     v
                  SseHub --SSE /api/stream--> Tkinter client 1, 2, 3...
```

## Cấu trúc và trạng thái
```
docker-compose.yml          # Kafka 1 node (đã có sẵn, dùng được ngay)
backend/
  pom.xml, application.properties          # cấu hình backend và Kafka
  .../model/        Author, Category, Article
  .../repository/   repository JPA
  .../dto/          request/response và article event hiện tại
  .../service/      CRUD bài viết
  .../kafka/        cấu hình, producer và consumer
  .../sse/          broadcast SSE
  .../controller/   REST và stream endpoint
  .../exception/    xử lý not-found và API error
client/
  config.py, requirements.txt
  api.py, realtime.py
  ui/               các tab CRUD và realtime
  main.py           cửa sổ chính
```

## Trạng thái giai đoạn 1
- CRUD bài viết được kiểm tra qua validation và xử lý không tìm thấy.
- Danh sách bài viết có thể lọc theo chuyên mục và được sắp xếp mới nhất trước.
- Danh sách chuyên mục/tác giả được sắp xếp mới nhất trước.
- Backend tự tạo dữ liệu mẫu chuyên mục, tác giả và bài viết khi database H2 trống.
- README mô tả trạng thái hiện tại thay vì các TODO khung dự án.

Database H2 là in-memory, Kafka chạy một node theo `docker-compose.yml`, và SSE lưu subscriber trong memory. Event được lưu 7 ngày để gửi bù, nhưng vẫn mất khi khởi động lại backend vì H2 nằm trong bộ nhớ.

## Chạy
```bash
docker compose up -d                   # Kafka
cd backend && mvn spring-boot:run      # backend :8080 (H2 console: /h2-console)
cd client
python -m pip install -r requirements.txt
py main.py
```
Yêu cầu: Java 17+, Maven, Docker, Python 3.10+ (Linux: `sudo apt install python3-tk`).
Client ở máy khác: đặt biến môi trường `NEWS_API_URL=http://<IP-backend>:8080`.

## Test
```bash
cd backend && mvn test
cd ../client && python -m unittest discover -s tests -p "test_*.py" -v
```

## Giao diện
- Giao diện hỗ trợ theme sáng/tối; lựa chọn được lưu tại `client/theme.json`.
- Shortcut: `Ctrl+L` (light), `Ctrl+D` (dark), `Ctrl+R` (làm mới tab hiện tại).
- Các thao tác xóa bài viết yêu cầu xác nhận.
- Tab Bài viết có phân trang (Trước/Sau, chọn 10/20/50/100 dòng mỗi trang).
- Event Monitor là tab realtime duy nhất; tab Tin mới đã được bỏ.
- Thanh trạng thái hiển thị kết nối SSE, thời điểm nhận event cuối và số lần reconnect.
- Khi có event, tab Bài viết và Dashboard tự làm mới; bài đang soạn được giữ nguyên.
- Client mất kết nối rồi nối lại sẽ nhận bù các tin đã lỡ (tối đa 500 tin mới nhất), không lặp.
- Ô **Theo dõi** ở góc trên bên phải: chỉ nhận tin của một chuyên mục. Khi đó danh sách cũng chỉ tự làm mới theo tin của chuyên mục này.
- Double-click một bài ở tab Bài viết hoặc Dashboard để xem chi tiết.

## Demo
Kịch bản, ảnh chụp và log: [docs/demo.md](docs/demo.md).

## API hiện tại
| Method | URL |
|---|---|
| GET, POST | `/api/articles` (GET hỗ trợ `keyword`, `categoryId`, `authorId`, `page`, `size`, `sort`) |
| GET, PUT, DELETE | `/api/articles/{id}` |
| GET, POST, PUT, DELETE | `/api/categories[/{id}]`, `/api/authors[/{id}]` |
| GET | `/api/stream` (SSE; hỗ trợ `categoryId` và header `Last-Event-ID` để nhận bù event) |
| GET | `/api/dashboard/stats` |
