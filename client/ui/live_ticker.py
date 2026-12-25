import tkinter as tk
from tkinter import ttk


class LiveTicker(ttk.Frame):
    def __init__(self, parent):
        super().__init__(parent)
        self.status_var = tk.StringVar(value="RECONNECTING")
        self.event_var = tk.StringVar(value="Chưa có event realtime")

        ttk.Label(self, text="SSE:", width=6).pack(side="left")
        ttk.Label(self, textvariable=self.status_var).pack(side="left", padx=(0, 12))
        ttk.Label(self, textvariable=self.event_var).pack(side="left", fill="x", expand=True)

    def set_status(self, status):
        self.status_var.set(status)

    def set_event(self, event):
        article = event.get("article") or {}
        title = article.get("title") or ""
        self.event_var.set(
            f"{event.get('eventType') or '?'} - "
            f"{title or ('Bài viết #' + str(event.get('articleId', '')))}"
        )
