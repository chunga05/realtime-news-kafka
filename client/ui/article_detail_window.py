import tkinter as tk
from tkinter import ttk

from articles import describe_status, display_title


class ArticleDetailWindow(tk.Toplevel):
    def __init__(self, parent, article):
        super().__init__(parent)
        self.title(f"Chi tiết bài viết #{article.get('id', '')}")
        self.geometry("620x480")

        fields = (
            ("Tiêu đề", display_title(article)),
            ("Trạng thái", describe_status(article)),
            ("Chuyên mục", article.get("categoryName", "")),
            ("Tác giả", article.get("authorName", "")),
            ("Created", article.get("createdAt", "")),
            ("Updated", article.get("updatedAt", "")),
        )
        for index, (label, value) in enumerate(fields):
            ttk.Label(self, text=f"{label}:").grid(
                row=index, column=0, sticky="nw", padx=10, pady=5)
            ttk.Label(self, text=str(value), wraplength=480).grid(
                row=index, column=1, sticky="nw", padx=10, pady=5)

        ttk.Label(self, text="Nội dung:").grid(
            row=len(fields), column=0, sticky="nw", padx=10, pady=5)
        content = tk.Text(self, height=16, wrap="word")
        content.insert("1.0", article.get("content", ""))
        content.configure(state="disabled")
        content.grid(row=len(fields), column=1, sticky="nsew",
                     padx=10, pady=5)
        self.rowconfigure(len(fields), weight=1)
        self.columnconfigure(1, weight=1)
