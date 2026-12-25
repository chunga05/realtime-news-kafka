import tkinter as tk
from tkinter import messagebox, ttk

from api import ApiError
from ui.article_detail_window import ArticleDetailWindow


class DashboardTab(ttk.Frame):
    def __init__(self, parent, api, realtime):
        super().__init__(parent, padding=10)
        self.api = api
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
        self.latest_articles = []
        self.realtime.subscribe(lambda _event: self.after(0, self.refresh), self.set_connection)
        self.refresh()

    def set_connection(self, status):
        self.connection_var.set(status)

    def refresh(self):
        self.status_var.set("Đang tải...")
        try:
            data = self.api.dashboard_stats()
            self.status_var.set("Không có bài viết mới." if not data["latestArticles"] else "")
            self.article_var.set(str(data["articleCount"]))
            self.category_var.set(str(data["categoryCount"]))
            self.author_var.set(str(data["authorCount"]))
            self.latest_articles = data["latestArticles"]
            for item in self.tree.get_children():
                self.tree.delete(item)
            for article in self.latest_articles:
                self.tree.insert("", "end", iid=str(article["id"]), values=(
                    article["id"], article["title"],
                    article["categoryName"], article["authorName"],
                    article["createdAt"]))
        except ApiError as exc:
            self.status_var.set("Lỗi tải dashboard.")
            messagebox.showerror("Lỗi", str(exc))

    def open_detail(self, _event=None):
        selection = self.tree.selection()
        if not selection:
            return
        article_id = int(selection[0])
        try:
            article = self.api.get("articles", article_id)
            ArticleDetailWindow(self.winfo_toplevel(), article)
        except ApiError as exc:
            messagebox.showerror("Lỗi", str(exc))
