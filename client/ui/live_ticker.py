import tkinter as tk
from tkinter import ttk

from articles import display_title


class LiveTicker(ttk.Frame):
    ALL = "Tất cả"

    def __init__(self, parent, on_follow):
        """on_follow: hàm nhận id chuyên mục cần theo dõi (None = tất cả)."""
        super().__init__(parent)
        self.on_follow = on_follow
        self.categories = {}
        self.followed_id = None
        self.status_var = tk.StringVar(value="RECONNECTING")
        self.event_var = tk.StringVar(value="Chưa có event realtime")

        self.last_event_var = tk.StringVar(value="Nhận cuối: chưa có")
        self.reconnect_var = tk.StringVar(value="Reconnect: 0")

        # Xếp bên phải trước để tiêu đề dài không đẩy mất phần trạng thái.
        self.follow_combo = ttk.Combobox(
            self, state="readonly", width=18, values=(self.ALL,))
        self.follow_combo.set(self.ALL)
        self.follow_combo.pack(side="right", padx=(4, 0))
        self.follow_combo.bind("<<ComboboxSelected>>", lambda _event: self._follow())
        ttk.Label(self, text="Theo dõi:").pack(side="right", padx=(12, 0))
        ttk.Label(self, textvariable=self.reconnect_var).pack(side="right", padx=(12, 0))
        ttk.Label(self, textvariable=self.last_event_var).pack(side="right", padx=(12, 0))
        ttk.Label(self, text="SSE:", width=6).pack(side="left")
        ttk.Label(self, textvariable=self.status_var).pack(side="left", padx=(0, 12))
        self.event_label = ttk.Label(self, textvariable=self.event_var)
        self.event_label.pack(side="left", fill="x", expand=True)

    def set_categories(self, categories):
        """categories: {nhãn: id}. Chuyên mục đang theo dõi bị xóa thì về Tất cả."""
        self.categories = dict(categories)
        self.follow_combo["values"] = (self.ALL, *self.categories)
        self.follow_combo.set(next(
            (name for name, value in self.categories.items() if value == self.followed_id),
            self.ALL))
        self._follow()

    def _follow(self):
        category_id = self.categories.get(self.follow_combo.get())
        if category_id != self.followed_id:
            self.followed_id = category_id
            self.on_follow(category_id)

    def set_status(self, status, reconnect_count=0):
        self.status_var.set(status)
        self.reconnect_var.set(f"Reconnect: {reconnect_count}")

    def set_received(self, received_at):
        self.last_event_var.set(f"Nhận cuối: {received_at:%H:%M:%S}")

    def set_event(self, event):
        article = event.get("article") or {}
        title = display_title(article)
        self.event_label.configure(foreground="#d93025" if article.get("breaking") else "")
        self.event_var.set(
            f"{event.get('eventType') or '?'} - "
            f"{title or ('Bài viết #' + str(event.get('articleId', '')))}"
        )
