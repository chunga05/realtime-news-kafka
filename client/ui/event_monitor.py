import tkinter as tk
from tkinter import ttk
from datetime import datetime

from articles import NOTIFY_EVENTS, display_title


class EventMonitor(ttk.Frame):
    def __init__(self, parent):
        super().__init__(parent, padding=8)
        controls = ttk.Frame(self)
        controls.pack(fill="x", pady=(0, 8))

        ttk.Label(controls, text="Lọc event:").pack(side="left")
        self.filter_var = tk.StringVar(value="ALL")
        filter_combo = ttk.Combobox(
            controls,
            textvariable=self.filter_var,
            state="readonly",
            values=("ALL", "ARTICLE_PUBLISHED", "ARTICLE_UPDATED",
                    "ARTICLE_ARCHIVED", "ARTICLE_DELETED"),
            width=22,
        )
        filter_combo.pack(side="left", padx=(5, 10))
        filter_combo.bind("<<ComboboxSelected>>", lambda _event: self.apply_filter())
        ttk.Button(controls, text="Clear", command=self.clear).pack(side="left")

        columns = ("time", "type", "id", "title", "status")
        self.tree = ttk.Treeview(self, columns=columns, show="headings")
        for column, label in (
            ("time", "Thời gian"),
            ("type", "Loại"),
            ("id", "Article ID"),
            ("title", "Tiêu đề"),
            ("status", "Trạng thái"),
        ):
            self.tree.heading(column, text=label)

        self.tree.column("time", width=150)
        self.tree.column("type", width=150)
        self.tree.column("id", width=80, anchor="center")
        self.tree.column("title", width=300)
        self.tree.column("status", width=100)
        # Nền luôn sáng nên cố định chữ tối để đọc được ở cả theme tối.
        self.tree.tag_configure("created", background="#d8f3dc", foreground="#202124")
        self.tree.tag_configure("updated", background="#fff3bf", foreground="#202124")
        self.tree.tag_configure("archived", background="#e9ecef", foreground="#202124")
        self.tree.tag_configure("breaking", background="#b00020", foreground="#ffffff")
        self.tree.tag_configure("deleted", background="#ffc9c9", foreground="#202124")
        self.tree.pack(fill="both", expand=True)

        self.rows = []

    def add_event(self, event):
        article = event.get("article") or {}
        row = (
            datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            event.get("eventType") or "",
            str(event.get("articleId") or ""),
            display_title(article),
            "RECEIVED",
        )
        self.rows.append((row, self._tag(event)))
        if len(self.rows) > 100:
            del self.rows[:-100]
        self.apply_filter()

    @staticmethod
    def _tag(event):
        event_type = event.get("eventType")
        if event_type in NOTIFY_EVENTS:
            breaking = (event.get("article") or {}).get("breaking")
            return "breaking" if breaking else "created"
        return {
            "ARTICLE_UPDATED": "updated",
            "ARTICLE_ARCHIVED": "archived",
            "ARTICLE_DELETED": "deleted",
        }.get(event_type, "")

    def apply_filter(self):
        for item in self.tree.get_children():
            self.tree.delete(item)

        selected = self.filter_var.get()
        for row, tag in reversed(self.rows):
            if selected != "ALL" and row[1] != selected:
                continue
            self.tree.insert("", "end", values=row, tags=(tag,) if tag else ())

    def clear(self):
        self.rows.clear()
        self.apply_filter()
