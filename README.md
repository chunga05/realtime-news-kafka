# Khung dự án: Hệ thống quản lý tin tức và thông báo thời gian thực
Spring Boot + Spring Kafka (backend) và Tkinter (client). Đây là **khung**: các file `TODO` là phần nhóm tự code.

## Kiến trúc
```
Tkinter --REST--> Spring Boot --JPA--> H2
                     | Producer (KafkaTemplate)
                     v
              Kafka topic "news.article.created"
                     | Consumer (@KafkaListener)
                     v
                  SseHub --SSE /api/stream--> Tkinter client 1, 2, 3...
```

## Cấu trúc và việc cần làm
```
docker-compose.yml          # Kafka 1 node (đã có sẵn, dùng được ngay)
backend/
  pom.xml, application.properties          # đã cấu hình sẵn
  .../model/        Author, Category, Article     TODO: getter/setter, @PrePersist/@PreUpdate
  .../repository/   3 interface JPA               (đã có)
  .../dto/          ArticleRequest (có sẵn), ArticleResponse.from, ArticleEvent.created   TODO
  .../service/      ArticleService                TODO: CRUD + gọi Producer khi tạo bài
  .../kafka/        KafkaTopicConfig, NewsProducer, NewsConsumer   TODO: phần trọng tâm của đề
  .../sse/          SseHub                        TODO: subscribe, broadcast
  .../controller/   Article/Category/Author/StreamController       TODO: gọi service/repo
  .../exception/    NotFoundException (có sẵn), ApiExceptionHandler   TODO
client/
  config.py, requirements.txt                    # có sẵn
  api.py            TODO: gọi REST bằng requests
  realtime.py       TODO: luồng nền nhận SSE + queue
  ui/               TODO: SimpleCrudTab, ArticleTab, LivePanel
  main.py           TODO: ghép các tab thành cửa sổ chính
```

## Thứ tự gợi ý
1. Model + Controller/Service CRUD, thử bằng `curl` hoặc Postman.
2. `KafkaTopicConfig` -> `NewsProducer` -> `NewsConsumer` (xem log để thấy message đi qua Kafka).
3. `SseHub` + `StreamController`, thử bằng `curl -N localhost:8080/api/stream`.
4. Client: `api.py` -> các tab CRUD -> `realtime.py` + `LivePanel`.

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

## API cần làm
| Method | URL |
|---|---|
| GET, POST | `/api/articles` (GET có `?categoryId=`) |
| GET, PUT, DELETE | `/api/articles/{id}` |
| GET, POST, PUT, DELETE | `/api/categories[/{id}]`, `/api/authors[/{id}]` |
| GET | `/api/stream` (SSE) |
