"""Nhận tin mới theo thời gian thực từ backend (Server-Sent Events).

Gợi ý thiết kế: Tkinter không thread-safe, nên luồng nền KHÔNG được chạm vào widget.
Luồng nền chỉ bỏ dữ liệu vào queue.Queue; luồng giao diện gọi pump() định kỳ
(root.after) để lấy ra và cập nhật giao diện.
"""
import queue
import threading


class RealtimeClient:
    def __init__(self, url: str):
        self.url = url
        self._queue = queue.Queue()
        self._stop = threading.Event()
        self._thread = None
        self._news_listeners = []
        self._status_listeners = []
        self.status = "Đang kết nối..."

    def subscribe(self, on_news, on_status=None):
        # TODO: đăng ký hàm callback nhận tin mới (và trạng thái kết nối)
        pass

    def unsubscribe(self, on_news, on_status=None):
        # TODO: gỡ callback (dùng khi đóng cửa sổ phụ)
        pass

    def pump(self):
        # TODO: lấy hết dữ liệu trong queue, gọi các callback tương ứng (chạy ở luồng giao diện)
        pass

    def start(self):
        # TODO: tạo và chạy luồng nền (daemon=True) với target=self._run
        pass

    def stop(self):
        # TODO
        pass

    def _run(self):
        # TODO: vòng lặp kết nối tới self.url bằng requests.get(..., stream=True),
        #       mất kết nối thì chờ rồi kết nối lại
        pass

    def _read_events(self, resp):
        # TODO: đọc từng dòng SSE (resp.iter_lines): "event:", "data:", dòng trống = hết 1 sự kiện,
        #       dòng bắt đầu bằng ":" là heartbeat -> bỏ qua. Đặt resp.encoding = "utf-8".
        pass
