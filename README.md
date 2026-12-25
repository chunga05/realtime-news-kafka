# Hệ thống quản lý tin tức và thông báo thời gian thực
Spring Boot + Spring Kafka (backend) và Tkinter (client), có đăng nhập và phân quyền. Việc đã làm và sắp làm: [roadmap.md](roadmap.md).

## Kiến trúc
```
Tkinter --REST--> Spring Boot --JPA--> PostgreSQL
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
  .../service/      bài viết, tài khoản, nhật ký
  .../security/     token đăng nhập, người dùng hiện tại
  .../config/       quy tắc phân quyền (SecurityConfig), kiểm tra cấu hình
  .../kafka/        cấu hình, producer và consumer
  .../sse/          broadcast SSE
  .../controller/   REST và stream endpoint
  .../exception/    xử lý not-found và API error
client/
  config.py, requirements.txt
  api.py, realtime.py
  ui/               đăng nhập, màn hình chính và các tab
  main.py           cửa sổ gốc, chuyển giữa đăng nhập và màn hình chính
```

## Trạng thái giai đoạn 1
- CRUD bài viết được kiểm tra qua validation và xử lý không tìm thấy.
- Danh sách bài viết có thể lọc theo chuyên mục và được sắp xếp mới nhất trước.
- Danh sách chuyên mục/tác giả được sắp xếp mới nhất trước.
- Backend tự tạo dữ liệu mẫu khi database trống nếu `DEMO_DATA=true`.
- README mô tả trạng thái hiện tại thay vì các TODO khung dự án.

Kafka chạy một node và SSE lưu subscriber trong memory. Event được lưu 7 ngày để gửi bù cho client mất kết nối.

## Chạy
Yêu cầu: Java 17+, Maven, Docker, Python 3.10+ (Linux: `sudo apt install python3-tk`).

1. Chép `.env.example` thành `.env` ở thư mục gốc, đổi `DB_PASSWORD`, điền `JWT_SECRET` (tối thiểu 32 ký tự) và `ADMIN_PASSWORD` (tối thiểu 8 ký tự). Docker và backend cùng đọc file này; không commit nó.
2. Khởi động Kafka và PostgreSQL:
   ```bash
   docker compose up -d
   ```
3. Chạy backend ở cổng 8080:
   ```bash
   cd backend
   mvn spring-boot:run
   ```

- Dữ liệu được giữ sau khi khởi động lại. `DEMO_DATA=true` tạo dữ liệu mẫu khi database trống.
- PostgreSQL dùng cổng 5433 trên máy để tránh trùng với bản cài sẵn ở 5432; đổi bằng `DB_PORT`.
- Dừng nhưng giữ dữ liệu: `docker compose down`. Thêm `-v` sẽ **xóa toàn bộ dữ liệu**, dùng khi muốn làm lại từ đầu.
- Tài khoản ADMIN đầu tiên được tạo từ `ADMIN_USERNAME`/`ADMIN_PASSWORD` khi chưa có tài khoản nào. Đổi hai giá trị này sau đó không có tác dụng.
- Đổi `JWT_SECRET` thì mọi người phải đăng nhập lại.
- `DB_PASSWORD` chỉ có tác dụng ở lần tạo database đầu tiên. Đổi trong `.env` sau đó không đổi mật khẩu của database đã có.

### Client
```bash
cd client
python -m pip install -r requirements.txt
py main.py
```
Client ở máy khác: đặt biến môi trường `NEWS_API_URL=http://<IP-backend>:8080`.

### Thay đổi schema
Schema do Flyway quản lý trong `backend/src/main/resources/db/migration`. Khi đổi entity, thêm file mới như `V4__add_article_tags.sql`; không sửa file đã chạy.

## Test
Test backend tự tạo PostgreSQL tạm bằng Testcontainers nên cần Docker đang chạy; không cần `docker compose up` và không đụng tới dữ liệu thật.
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

## Tài khoản và phân quyền
| Vai trò | Quyền |
|---|---|
| VIEWER | Đọc bài đã đăng, nhận thông báo |
| EDITOR | Thêm: tạo, sửa, đăng, xóa vào thùng rác; quản lý chuyên mục và tác giả |
| ADMIN | Thêm: xóa vĩnh viễn, quản lý tài khoản, xem nhật ký thao tác |

- Backend kiểm tra quyền ở mọi API; client chỉ ẩn những gì vai trò không dùng được.
- ADMIN tạo tài khoản, đổi vai trò, khóa và đặt lại mật khẩu ở tab **Tài khoản**. Người bị ảnh hưởng phải đăng nhập lại ngay.
- Đổi mật khẩu của mình và đăng xuất: nút tên tài khoản ở góc trên bên phải. Đổi mật khẩu sẽ đăng xuất các máy khác.
- Phiên đăng nhập kéo dài 8 giờ. Khi hết phiên, cùng người đó đăng nhập lại thì bài đang soạn vẫn còn.
- Tab **Nhật ký** ghi đăng nhập và mọi thay đổi về bài viết, chuyên mục, tác giả, tài khoản. `system` là việc backend tự làm, như đăng bài hẹn giờ.

Giới hạn hiện tại: API chạy HTTP không mã hóa, nên mật khẩu và token có thể bị đọc trộm trên mạng chung; chỉ dùng trong mạng tin cậy hoặc đặt sau HTTPS. Chưa giới hạn số lần đăng nhập sai.

## Quy trình biên tập
```
Nháp --Đăng / tới giờ hẹn--> Đã đăng --Lưu trữ--> Lưu trữ --Đăng lại--> Đã đăng
Xóa (từ mọi trạng thái) --> Thùng rác --Khôi phục--> Nháp
```
- Người đọc chỉ nhận popup, ticker và badge khi bài được đăng. Sửa, lưu trữ hoặc xóa bài đã đăng chỉ hiện trong Event Monitor.
- Hẹn giờ theo giờ của máy chạy backend, sai lệch vài giây. Bài tới giờ trong lúc backend tắt sẽ được đăng khi backend chạy lại.
- Hai người sửa cùng một bài: người lưu sau được báo và có thể tải bản mới nhất, không ghi đè.
- Mỗi lần sửa nội dung tạo một phiên bản trong lịch sử; khôi phục phiên bản cũ cũng tạo phiên bản mới.
- Chuyên mục/tác giả chỉ xóa được khi không còn bài nào, kể cả trong thùng rác.

| Event | Khi nào | Thông báo người đọc |
|---|---|---|
| `ARTICLE_PUBLISHED` | Đăng ngay, tới giờ hẹn, đăng lại | Có |
| `ARTICLE_UPDATED`, `ARTICLE_ARCHIVED`, `ARTICLE_DELETED` | Thay đổi ở bài đã đăng | Không |
| `ARTICLE_CHANGED` | Thay đổi ở bài chưa công khai; không kèm nội dung | Không, chỉ làm mới danh sách |

## Demo
Kịch bản, ảnh chụp và log: [docs/demo.md](docs/demo.md).

## API hiện tại
Mọi API trừ đăng nhập cần header `Authorization: Bearer <token>`. `401`: chưa đăng nhập hoặc hết phiên. `403`: không đủ quyền.

| Method | URL |
|---|---|
| POST | `/api/auth/login` (`username`, `password`; trả về `token`), `/api/auth/password` (`currentPassword`, `newPassword`) |
| GET, POST, PUT | `/api/users[/{id}]`, POST `/api/users/{id}/password` (ADMIN) |
| GET | `/api/audit-logs` (ADMIN; hỗ trợ `username`, `page`, `size`) |
| GET, POST | `/api/articles` (POST tạo nháp trừ khi `status` là `PUBLISHED`; GET hỗ trợ `keyword`, `categoryId`, `authorId`, `status`, `trash`, `page`, `size`, `sort`) |
| GET, PUT, DELETE | `/api/articles/{id}` (PUT cần `version`; DELETE chuyển vào thùng rác) |
| POST | `/api/articles/{id}/publish`, `/schedule`, `/archive` (cần `version`; `schedule` nhận thêm `publishAt`) |
| POST, DELETE | `/api/articles/{id}/restore`, `/api/articles/{id}/permanent` (chỉ với bài trong thùng rác) |
| GET, POST | `/api/articles/{id}/revisions`, `/api/articles/{id}/revisions/{revisionId}/restore` |
| GET, POST, PUT, DELETE | `/api/categories[/{id}]`, `/api/authors[/{id}]` |
| GET | `/api/stream` (SSE; hỗ trợ `categoryId` và header `Last-Event-ID` để nhận bù event) |
| GET | `/api/dashboard/stats` |
