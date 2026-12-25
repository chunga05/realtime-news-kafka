# Kịch bản demo

Mục tiêu: cho thấy một thao tác trên bài viết đi qua Kafka rồi tới mọi client đang mở, và client tự kết nối lại khi backend gián đoạn. Thời lượng khoảng 5–7 phút.

## Chuẩn bị

Mở từng terminal từ thư mục gốc dự án:

```powershell
docker compose up -d                  # Terminal 1: Kafka và PostgreSQL (cần .env)
cd backend; mvn spring-boot:run       # Terminal 2: backend, giữ mở để xem log
cd client; py main.py                 # Terminal 3, 4, 5: mỗi terminal một client
```

- Đợi log backend có dòng `partitions assigned` rồi mới bắt đầu.
- Kiểm tra cả ba client hiện `SSE: CONNECTED`.
- Client 1 mở tab **Bài viết**, client 2 mở **Dashboard**, client 3 mở **Event Monitor**.

## Các bước

| # | Thao tác | Kết quả cần chỉ ra |
|---|---|---|
| 1 | Client 1: nhập bài mới, bấm **Đăng bài** | Cả ba client hiện popup và ticker `ARTICLE_CREATED`; Dashboard ở client 2 tăng số bài |
| 2 | Terminal backend | Dòng `Sent` và `Received` có cùng partition và offset |
| 3 | Client 1: chọn bài, sửa tiêu đề, bấm **Cập nhật** | Event Monitor có dòng vàng `ARTICLE_UPDATED` |
| 4 | Client 1: double-click bài viết | Cửa sổ chi tiết mở ra |
| 5 | Client 1: bấm **Xóa** và xác nhận | Event Monitor có dòng đỏ `ARTICLE_DELETED` |
| 6 | Client 3: chọn một chuyên mục ở ô **Theo dõi**, rồi client 1 đăng bài ở chuyên mục khác | Client 3 không nhận, client 2 vẫn nhận; sau đó chọn lại **Tất cả** |
| 7 | Terminal backend: nhấn `Ctrl+C` | Client chuyển sang `RECONNECTING`, số `Reconnect` tăng dần |
| 8 | Chạy lại backend | Client tự về `CONNECTED`, không cần mở lại |
| 9 | Client 1: đăng thêm một bài | Cả ba client lại nhận được event |

## Ảnh và log đã chụp

Chụp từ một lần chạy với Kafka thật và ba client, thao tác do script điều khiển.

| Nội dung | File |
|---|---|
| Popup tin mới | [popup.png](images/popup.png) |
| Dashboard sau khi đăng bài | [dashboard.png](images/dashboard.png) |
| Tab Bài viết và ticker | [bai-viet.png](images/bai-viet.png) |
| Cửa sổ chi tiết | [chi-tiet.png](images/chi-tiet.png) |
| Hai client nhận cùng event | [client 2](images/event-monitor-client2.png), [client 3](images/event-monitor-client3.png) |
| Mất kết nối | [mat-ket-noi.png](images/mat-ket-noi.png) |
| Sau khi kết nối lại | [ket-noi-lai.png](images/ket-noi-lai.png) |
| Log Producer/Consumer | [demo-log.txt](demo-log.txt) |

![Event Monitor ở client 2](images/event-monitor-client2.png)

## Lưu ý khi trình bày

- **Dữ liệu được giữ khi chạy lại backend.** Muốn bắt đầu demo với dữ liệu mẫu sạch: `docker compose down -v`, rồi `docker compose up -d` và chạy lại backend. Lệnh này xóa toàn bộ dữ liệu.
- **Dừng backend bằng `Ctrl+C`, không tắt ngang tiến trình.** Nếu tắt ngang, Kafka giữ chỗ của consumer cũ khoảng 45 giây, nên event đến chậm sau khi chạy lại.
- **Muốn demo gửi bù tin**, hãy chạy một client trên máy khác, ngắt mạng máy đó, đăng bài rồi nối lại. Tắt backend không thể hiện được phần này, vì lúc đó không đăng được bài.
- **Rút mạng có thể mất tới 45 giây mới hiện `RECONNECTING`**, vì client chờ hết thời gian im lặng rồi mới coi kết nối là đã chết.
- **Ảnh chụp có trước khi thêm ô Theo dõi**, nên góc trên bên phải khác đôi chút so với giao diện hiện tại.
