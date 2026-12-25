import tkinter as tk
from tkinter import ttk
from datetime import datetime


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
            values=("ALL", "ARTICLE_CREATED", "ARTICLE_UPDATED", "ARTICLE_DELETED"),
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
        self.tree.tag_configure("deleted", background="#ffc9c9", foreground="#202124")
        self.tree.pack(fill="both", expand=True)

        self.rows = []

    def add_event(self, event):
        article = event.get("article") or {}
        row = (
            datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            event.get("eventType") or "",
            str(event.get("articleId") or ""),
            article.get("title") or "",
            "RECEIVED",
        )
        self.rows.append(row)
        if len(self.rows) > 100:
            del self.rows[:-100]
        self.apply_filter()

    def apply_filter(self):
        for item in self.tree.get_children():
            self.tree.delete(item)

        selected = self.filter_var.get()
        for row in reversed(self.rows):
            if selected != "ALL" and row[1] != selected:
                continue
            tag = {
                "ARTICLE_CREATED": "created",
                "ARTICLE_UPDATED": "updated",
                "ARTICLE_DELETED": "deleted",
            }.get(row[1], "")
            self.tree.insert("", "end", values=row, tags=(tag,) if tag else ())

    def clear(self):
        self.rows.clear()
        self.apply_filter()
