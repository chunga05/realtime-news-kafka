import tkinter as tk
from tkinter import ttk


class LiveTicker(ttk.Frame):
    def __init__(self, parent):
        super().__init__(parent)
        self.status_var = tk.StringVar(value="RECONNECTING")
        self.event_var = tk.StringVar(value="Chưa có event realtime")

        self.last_event_var = tk.StringVar(value="Nhận cuối: chưa có")
        self.reconnect_var = tk.StringVar(value="Reconnect: 0")

        # Xếp bên phải trước để tiêu đề dài không đẩy mất phần trạng thái.
        ttk.Label(self, textvariable=self.reconnect_var).pack(side="right", padx=(12, 0))
        ttk.Label(self, textvariable=self.last_event_var).pack(side="right", padx=(12, 0))
        ttk.Label(self, text="SSE:", width=6).pack(side="left")
        ttk.Label(self, textvariable=self.status_var).pack(side="left", padx=(0, 12))
        ttk.Label(self, textvariable=self.event_var).pack(side="left", fill="x", expand=True)

    def set_status(self, status, reconnect_count=0):
        self.status_var.set(status)
        self.reconnect_var.set(f"Reconnect: {reconnect_count}")

    def set_event(self, event, received_at):
        self.last_event_var.set(f"Nhận cuối: {received_at:%H:%M:%S}")
        article = event.get("article") or {}
        title = article.get("title") or ""
        self.event_var.set(
            f"{event.get('eventType') or '?'} - "
            f"{title or ('Bài viết #' + str(event.get('articleId', '')))}"
        )
