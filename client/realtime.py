"""Nhận tin mới theo thời gian thực từ backend (Server-Sent Events).

Gợi ý thiết kế: Tkinter không thread-safe, nên luồng nền KHÔNG được chạm vào widget.
Luồng nền chỉ bỏ dữ liệu vào queue.Queue; luồng giao diện gọi pump() định kỳ
(root.after) để lấy ra và cập nhật giao diện.
"""
import queue
import threading
import json
from collections import deque
from datetime import datetime

import requests


class RealtimeClient:
    CONNECTED = "CONNECTED"
    RECONNECTING = "RECONNECTING"
    DISCONNECTED = "DISCONNECTED"
    ERROR = "ERROR"
    UNAUTHORIZED = "UNAUTHORIZED"  # phiên đăng nhập hết hiệu lực; không tự kết nối lại

    # Backend ping mỗi 15 giây; im lặng quá mức này nghĩa là kết nối đã chết.
    READ_TIMEOUT = 45
    RETRY_DELAY = 3

    def __init__(self, url: str, token=None):
        self.url = url
        self.token = token
        self._queue = queue.Queue()
        self._stop = threading.Event()
        self._stream_lock = threading.Lock()
        self._last_event_id = None
        self._seen_ids = deque(maxlen=1000)
        self.category_id = None
        self._news_listeners = []
        self._status_listeners = []
        self._listeners_lock = threading.Lock()
        self.status = self.RECONNECTING
        self.reconnect_count = 0
        self.last_event_at = None

    def subscribe(self, on_news, on_status=None):
        with self._listeners_lock:
            if on_news not in self._news_listeners:
                self._news_listeners.append(on_news)
            if on_status is not None and on_status not in self._status_listeners:
                self._status_listeners.append(on_status)

        if on_status is not None:
            on_status(self.status)

    def unsubscribe(self, on_news, on_status=None):
        with self._listeners_lock:
            if on_news in self._news_listeners:
                self._news_listeners.remove(on_news)
            if on_status is not None and on_status in self._status_listeners:
                self._status_listeners.remove(on_status)

    def pump(self):
        while True:
            try:
                kind, data = self._queue.get_nowait()
            except queue.Empty:
                break

            if kind == "status":
                self.status = data
                with self._listeners_lock:
                    listeners = list(self._status_listeners)
                for callback in listeners:
                    callback(data)
            elif kind == "news":
                self.last_event_at = datetime.now()
                with self._listeners_lock:
                    listeners = list(self._news_listeners)
                for callback in listeners:
                    callback(data)

    def start(self):
        """Mở kết nối mới; kết nối cũ (nếu có) bị bỏ."""
        with self._stream_lock:
            self._stop.set()
            self._stop = stop = threading.Event()
        threading.Thread(target=self._run, args=(stop,), daemon=True).start()

    def stop(self):
        with self._stream_lock:
            self._stop.set()

    def set_category(self, category_id):
        """Chỉ nhận tin của một chuyên mục (None = tất cả)."""
        if category_id == self.category_id:
            return
        self.category_id = category_id
        self._queue.put(("status", self.RECONNECTING))
        # Luồng cũ có thể đang chờ dữ liệu; nó tự thoát ở ping kế tiếp.
        self.start()

    def _emit(self, stop, kind, data):
        """Luồng đã bị thay thế thì không được báo gì thêm."""
        with self._stream_lock:
            if not stop.is_set():
                self._queue.put((kind, data))

    def _run(self, stop):
        while not stop.is_set():
            try:
                params = {} if self.category_id is None else {"categoryId": self.category_id}
                headers = {"Authorization": f"Bearer {self.token}"} if self.token else {}
                if self._last_event_id is not None:
                    headers["Last-Event-ID"] = self._last_event_id
                with requests.get(self.url, params=params, headers=headers, stream=True,
                                  timeout=(5, self.READ_TIMEOUT)) as resp:
                    if resp.status_code == 401:
                        self._emit(stop, "status", self.UNAUTHORIZED)
                        return
                    resp.raise_for_status()
                    self._emit(stop, "status", self.CONNECTED)
                    self._read_events(resp, stop)
                self._emit(stop, "status", self.DISCONNECTED)
            except requests.RequestException:
                self._emit(stop, "status", self.ERROR)

            if not stop.is_set():
                self.reconnect_count += 1
                self._emit(stop, "status", self.RECONNECTING)
                stop.wait(self.RETRY_DELAY)

    def _read_events(self, resp, stop):
        event, event_id, data_lines = None, None, []

        # Tách dòng trên bytes: tách trên str sẽ cắt nhầm ở các ký tự như U+2028.
        for raw_line in resp.iter_lines():
            if stop.is_set():
                return
            line = raw_line.decode("utf-8", errors="replace")
            if line == "":
                self._dispatch(stop, event, event_id, "\n".join(data_lines))
                event, event_id, data_lines = None, None, []
                continue

            field, _, value = line.partition(":")
            value = value.removeprefix(" ")
            if field == "event":
                event = value
            elif field == "id":
                event_id = value
            elif field == "data":
                data_lines.append(value)

    def _dispatch(self, stop, event, event_id, data):
        payload = None
        if event == "news" and data:
            try:
                payload = json.loads(data)
            except json.JSONDecodeError:
                pass

        with self._stream_lock:
            if stop.is_set():
                return
            if isinstance(payload, dict) and payload.get("eventType"):
                seen_id = payload.get("eventId")
                # Backend có thể gửi lại event khi client kết nối lại.
                if seen_id is None or seen_id not in self._seen_ids:
                    if seen_id is not None:
                        self._seen_ids.append(seen_id)
                    self._queue.put(("news", payload))
            if event_id:
                self._last_event_id = event_id
