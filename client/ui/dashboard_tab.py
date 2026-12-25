import tkinter as tk
from tkinter import messagebox, ttk

from ui.article_detail_window import ArticleDetailWindow


class DashboardTab(ttk.Frame):
    def __init__(self, parent, api, tasks, realtime):
        super().__init__(parent, padding=10)
        self.api, self.tasks = api, tasks
        self.realtime = realtime

        controls = ttk.Frame(self)
        controls.pack(fill="x")
        ttk.Button(controls, text="Làm mới", command=self.refresh).pack(side="right")
        self.status_var = tk.StringVar(value="Đang tải...")
        ttk.Label(controls, textvariable=self.status_var).pack(side="left")

        cards = ttk.Frame(self)
        cards.pack(fill="x", pady=10)
        self.article_var = tk.StringVar(value="0")
        self.category_var = tk.StringVar(value="0")
        self.author_var = tk.StringVar(value="0")
        self.connection_var = tk.StringVar(value=realtime.status)
        for title, variable in (
            ("Bài viết", self.article_var),
            ("Chuyên mục", self.category_var),
            ("Tác giả", self.author_var),
        ):
            card = ttk.LabelFrame(cards, text=title, padding=12)
            card.pack(side="left", expand=True, fill="x", padx=5)
            ttk.Label(card, textvariable=variable, font=("TkDefaultFont", 18)).pack()

        ttk.Label(self, textvariable=self.connection_var).pack(anchor="w")

        columns = ("id", "title", "category", "author", "createdAt")
        self.tree = ttk.Treeview(self, columns=columns, show="headings", height=8)
        for column, label in (
            ("id", "ID"), ("title", "Tiêu đề"),
            ("category", "Chuyên mục"), ("author", "Tác giả"),
            ("createdAt", "Ngày đăng"),
        ):
            self.tree.heading(column, text=label)
        self.tree.pack(fill="both", expand=True, pady=(8, 0))
        self.tree.bind("<Double-1>", self.open_detail)
        self.reload()

    def set_connection(self, status):
        self.connection_var.set(status)

    def refresh(self):
        self.status_var.set("Đang tải...")
        self.reload()

    def reload(self):
        self.tasks.run(
            self.api.dashboard_stats,
            self._show_stats,
            lambda exc: self.status_var.set(f"Lỗi tải dashboard: {exc}"))

    def _show_stats(self, data):
        self.status_var.set("" if data["latestArticles"] else "Không có bài viết mới.")
        self.article_var.set(str(data["articleCount"]))
        self.category_var.set(str(data["categoryCount"]))
        self.author_var.set(str(data["authorCount"]))
        for item in self.tree.get_children():
            self.tree.delete(item)
        for article in data["latestArticles"]:
            self.tree.insert("", "end", iid=str(article["id"]), values=(
                article["id"], article["title"],
                article["categoryName"], article["authorName"],
                article["createdAt"]))

    def open_detail(self, _event=None):
        selection = self.tree.selection()
        if not selection:
            return
        article_id = int(selection[0])
        self.tasks.run(
            lambda: self.api.get("articles", article_id),
            lambda article: ArticleDetailWindow(self.winfo_toplevel(), article),
            lambda exc: messagebox.showerror("Lỗi", str(exc)))
