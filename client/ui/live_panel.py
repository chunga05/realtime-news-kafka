"""Bảng "Tin mới" theo thời gian thực. Dùng được trong tab hoặc cửa sổ riêng."""
import tkinter as tk
from tkinter import ttk
from datetime import datetime


class LivePanel(ttk.Frame):
    def __init__(self, parent, realtime, show_toast=True):
        super().__init__(parent, padding=8)
        self.realtime = realtime
        self.show_toast = show_toast

        topbar = ttk.Frame(self)
        topbar.pack(fill="x")

        self.status_var = tk.StringVar(value=realtime.status)
        ttk.Label(topbar, textvariable=self.status_var).pack(side="left")
        ttk.Button(topbar, text="Xóa danh sách", command=self._clear).pack(side="right")

        table_frame = ttk.Frame(self)
        table_frame.pack(fill="both", expand=True, pady=(8, 0))

        self.tree = ttk.Treeview(
            table_frame,
            columns=("time", "title", "category", "author"),
            show="headings",
        )
        self.tree.heading("time", text="Giờ nhận")
        self.tree.heading("title", text="Tiêu đề")
        self.tree.heading("category", text="Chuyên mục")
        self.tree.heading("author", text="Tác giả")
        self.tree.column("time", width=90, anchor="center")
        self.tree.column("title", width=300)
        self.tree.column("category", width=160)
        self.tree.column("author", width=160)

        scrollbar = ttk.Scrollbar(table_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        self.tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        self.realtime.subscribe(self.on_news, self._on_status)
        self.bind("<Destroy>", self._on_destroy)

    def _clear(self):
        for item in self.tree.get_children():
            self.tree.delete(item)

    def _on_status(self, status):
        self.status_var.set(status)

    def _on_destroy(self, event):
        if event.widget is self:
            self.realtime.unsubscribe(self.on_news, self._on_status)

    def on_news(self, event: dict):
        title = event.get("title") or ""
        category = event.get("category") or ""
        author = event.get("author") or ""
        received_at = datetime.now().strftime("%H:%M:%S")
        self.tree.insert(
            "",
            0,
            values=(received_at, title, category, author),
        )

        if self.show_toast:
            self._show_toast(title)

    def _show_toast(self, title):
        root = self.winfo_toplevel()
        toast = tk.Toplevel(root)
        toast.overrideredirect(True)
        toast.attributes("-topmost", True)

        width, height = 320, 70
        root.update_idletasks()
        screen_width = root.winfo_screenwidth()
        screen_height = root.winfo_screenheight()
        x = screen_width - width - 20
        y = screen_height - height - 50
        toast.geometry(f"{width}x{height}+{x}+{y}")

        ttk.Label(
            toast,
            text="Tin mới",
            font=("TkDefaultFont", 9, "bold"),
        ).pack(anchor="w", padx=12, pady=(10, 2))
        ttk.Label(toast, text=str(title), wraplength=296).pack(anchor="w", padx=12)
        toast.after(3000, toast.destroy)
