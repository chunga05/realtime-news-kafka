# Kịch bản demo

Mục tiêu: cho thấy một thao tác trên bài viết đi qua Kafka rồi tới mọi client đang mở, và client tự kết nối lại khi backend gián đoạn. Thời lượng khoảng 5–7 phút.

## Chuẩn bị

Mở từng terminal từ thư mục gốc dự án:

```powershell
docker compose up -d                  # Terminal 1: Kafka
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
| 6 | Terminal backend: nhấn `Ctrl+C` | Client chuyển sang `RECONNECTING`, số `Reconnect` tăng dần |
| 7 | Chạy lại backend | Client tự về `CONNECTED`, không cần mở lại |
| 8 | Client 1: bấm **Làm mới**, đăng thêm một bài | Cả ba client lại nhận được event |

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

- **Dữ liệu trở về ban đầu khi chạy lại backend**, vì H2 lưu trong bộ nhớ. ID bài viết cũng đếm lại từ đầu.
- **Dừng backend bằng `Ctrl+C`, không tắt ngang tiến trình.** Nếu tắt ngang, Kafka giữ chỗ của consumer cũ khoảng 45 giây, nên event đến chậm sau khi chạy lại.
- **Không bấm Làm mới khi backend đang tắt**, vì client sẽ hiện hộp thoại lỗi kết nối.
- **Tab Bài viết ở client khác chưa tự làm mới**; cần bấm **Làm mới**. Dashboard và Event Monitor thì tự cập nhật.
- **Tin phát ra lúc client mất kết nối chưa được gửi bù.** Phần này thuộc giai đoạn 1 của [roadmap](../roadmap.md).
