# Kịch bản demo

Mục tiêu: cho thấy bài viết đi từ nháp tới lúc đăng, thông báo qua Kafka tới mọi client đang mở, và client tự kết nối lại khi backend gián đoạn. Thời lượng khoảng 10 phút.

## Chuẩn bị

Mở từng terminal từ thư mục gốc dự án:

```powershell
docker compose up -d                  # Terminal 1: Kafka và PostgreSQL (cần .env)
cd backend; mvn spring-boot:run       # Terminal 2: backend, giữ mở để xem log
cd client; py main.py                 # Terminal 3, 4, 5: mỗi terminal một client
```

- Đợi log backend có dòng `partitions assigned` rồi mới bắt đầu.
- Đăng nhập client 3 bằng tài khoản ADMIN trong `.env`. Ở tab **Tài khoản**, tạo một EDITOR và một VIEWER.
- Đăng nhập client 1 bằng EDITOR, client 2 bằng VIEWER.
- Client 1 mở tab **Bài viết**, client 2 mở **Dashboard**, client 3 mở **Event Monitor**. Cả ba phải hiện `SSE: CONNECTED`.

## Các bước

| # | Thao tác | Kết quả cần chỉ ra |
|---|---|---|
| 1 | Client 1: nhập bài mới, bấm **Lưu nháp** | Danh sách ở client 3 tự có bài "Nháp"; client 2 (VIEWER) không thấy; không ai nhận popup |
| 2 | Client 1: bấm **Đăng** | Cả ba client hiện popup "Tin mới" và ticker; Event Monitor có dòng xanh `ARTICLE_PUBLISHED` |
| 3 | Terminal backend | Dòng `Sent` và `Received` có cùng partition và offset |
| 4 | Client 1: tạo bài khác, nhập giờ của phút kế tiếp, bấm **Đặt giờ** | Trạng thái "Hẹn ..."; tới giờ bài tự đăng và mọi client nhận popup |
| 5 | Client 1 và 3: cùng mở một bài. Client 3 sửa và lưu trước, client 1 lưu sau | Client 1 được báo bài đã bị thay đổi, không ghi đè |
| 6 | Client 1: bấm **Lịch sử**, chọn phiên bản cũ, bấm **Khôi phục phiên bản này** | Nội dung cũ trở lại |
| 7 | Client 1: tạo bài, chọn **Tin nóng**, bấm **Đăng** | Popup đỏ "TIN NÓNG", dòng đỏ đậm trong Event Monitor |
| 8 | Client 1: bấm **Lưu trữ** một bài, **Xóa** bài khác, rồi lọc **Thùng rác** và **Khôi phục** | Event Monitor ghi lại nhưng không có popup; bài khôi phục trở về "Nháp" |
| 9 | Client 3: chọn một chuyên mục ở ô **Theo dõi**, rồi client 1 đăng bài ở chuyên mục khác | Client 3 không nhận, client 2 vẫn nhận; sau đó chọn lại **Tất cả** |
| 10 | Terminal backend: nhấn `Ctrl+C`, đợi vài giây rồi chạy lại | Client chuyển sang `RECONNECTING`, sau đó tự về `CONNECTED` |
| 11 | Gọi thẳng API xóa bài bằng tài khoản VIEWER (lệnh bên dưới) | Nhận `403`, bài vẫn còn: quyền được kiểm tra ở backend, không chỉ ẩn nút |
| 12 | Client 3: tab **Tài khoản**, chọn VIEWER, bỏ **Cho phép đăng nhập**, bấm **Lưu quyền** | Sau vài giây client 2 bị đưa về màn hình đăng nhập và không vào lại được |
| 13 | Client 3: mở tab **Nhật ký** | Thấy ai đã làm gì, lúc nào |

Lệnh cho bước 11 (PowerShell; thay tài khoản và ID bài):

```powershell
$body = @{username="khach"; password="mat-khau"} | ConvertTo-Json
$login = Invoke-RestMethod http://localhost:8080/api/auth/login -Method Post -ContentType application/json -Body $body
curl.exe -i -X DELETE http://localhost:8080/api/articles/1 -H "Authorization: Bearer $($login.token)"
```

Nếu ít thời gian, ưu tiên các bước 1, 2, 3, 5, 10, 11 và 12.

## Ảnh và log đã chụp

Chụp khi chạy với Kafka, PostgreSQL thật và ba client, thao tác do script điều khiển. Lần chạy này dùng topic riêng `news.e2e.A`; chạy bình thường thì log hiện `news.article.events`.

| Nội dung | File |
|---|---|
| Đăng nhập | [dang-nhap.png](images/dang-nhap.png) |
| Quản lý tài khoản và nhật ký (ADMIN) | [tai-khoan.png](images/tai-khoan.png), [nhat-ky.png](images/nhat-ky.png) |
| Tab Bài viết của VIEWER, chỉ đọc | [nguoi-doc.png](images/nguoi-doc.png) |
| Tab Bài viết với bản nháp | [bai-viet.png](images/bai-viet.png) |
| Popup tin mới và tin nóng | [popup.png](images/popup.png), [tin-nong.png](images/tin-nong.png) |
| Dashboard sau khi đăng bài | [dashboard.png](images/dashboard.png) |
| Lịch sử chỉnh sửa | [lich-su.png](images/lich-su.png) |
| Thùng rác | [thung-rac.png](images/thung-rac.png) |
| Cửa sổ chi tiết | [chi-tiet.png](images/chi-tiet.png) |
| Hai client nhận cùng event | [client 2](images/event-monitor-client2.png), [client 3](images/event-monitor-client3.png) |
| Mất kết nối và kết nối lại | [mat-ket-noi.png](images/mat-ket-noi.png), [ket-noi-lai.png](images/ket-noi-lai.png) |
| Log Producer/Consumer | [demo-log.txt](demo-log.txt) |

![Event Monitor ở client 2](images/event-monitor-client2.png)

## Lưu ý khi trình bày

- **Dữ liệu được giữ khi chạy lại backend.** Muốn bắt đầu demo với dữ liệu mẫu sạch: `docker compose down -v`, rồi `docker compose up -d` và chạy lại backend. Lệnh này xóa toàn bộ dữ liệu.
- **Dừng backend bằng `Ctrl+C`, không tắt ngang tiến trình.** Nếu tắt ngang, Kafka giữ chỗ của consumer cũ khoảng 45 giây, nên event đến chậm sau khi chạy lại.
- **Muốn demo gửi bù tin**, hãy chạy một client trên máy khác, ngắt mạng máy đó, đăng bài rồi nối lại. Tắt backend không thể hiện được phần này, vì lúc đó không đăng được bài.
- **Rút mạng có thể mất tới 45 giây mới hiện `RECONNECTING`**, vì client chờ hết thời gian im lặng rồi mới coi kết nối là đã chết.
