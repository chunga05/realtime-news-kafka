"""Nhận tin mới theo thời gian thực từ backend (Server-Sent Events).

Gợi ý thiết kế: Tkinter không thread-safe, nên luồng nền KHÔNG được chạm vào widget.
Luồng nền chỉ bỏ dữ liệu vào queue.Queue; luồng giao diện gọi pump() định kỳ
(root.after) để lấy ra và cập nhật giao diện.
"""
import queue
import threading
import json
from datetime import datetime

import requests


class RealtimeClient:
    CONNECTED = "CONNECTED"
    RECONNECTING = "RECONNECTING"
    DISCONNECTED = "DISCONNECTED"
    ERROR = "ERROR"

    def __init__(self, url: str):
        self.url = url
        self._queue = queue.Queue()
        self._stop = threading.Event()
        self._thread = None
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
        if self._thread is not None and self._thread.is_alive():
            return

        self._stop.clear()
        self._thread = threading.Thread(target=self._run, daemon=True)
        self._thread.start()

    def stop(self):
        self._stop.set()

    def _run(self):
        while not self._stop.is_set():
            try:
                with requests.get(self.url, stream=True, timeout=(5, None)) as resp:
                    resp.raise_for_status()
                    resp.encoding = "utf-8"
                    if self._stop.is_set():
                        break
                    self._queue.put(("status", self.CONNECTED))
                    self._read_events(resp)
                if not self._stop.is_set():
                    self._queue.put(("status", self.DISCONNECTED))
            except requests.RequestException:
                if not self._stop.is_set():
                    self._queue.put(("status", self.ERROR))

            if not self._stop.is_set():
                self.reconnect_count += 1
                self._queue.put(("status", self.RECONNECTING))
                self._stop.wait(3)

    def _read_events(self, resp):
        event = None
        data_lines = []

        for line in resp.iter_lines(decode_unicode=True):
            if line is None:
                continue
            if line.startswith(":"):
                continue
            if line == "":
                if event == "news" and data_lines:
                    data = "\n".join(data_lines)
                    try:
                        payload = json.loads(data)
                    except json.JSONDecodeError:
                        payload = None
                        continue
                    if payload is not None and payload.get("eventType"):
                        self._queue.put(("news", payload))
                event = None
                data_lines = []
                continue

            if line.startswith("event:"):
                event = line[len("event:"):].strip()
            elif line.startswith("data:"):
                data = line[len("data:"):]
                if data.startswith(" "):
                    data = data[1:]
                data_lines.append(data)
