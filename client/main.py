"""Ứng dụng Tkinter: CRUD tin tức + nhận tin mới realtime.

Chạy:  python main.py   (chạy nhiều lần = nhiều máy khách)
"""
import tkinter as tk
from tkinter import ttk

import config
from api import NewsApi
from realtime import RealtimeClient
from ui.article_tab import ArticleTab
from ui.live_panel import LivePanel
from ui.simple_crud_tab import SimpleCrudTab


class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Quản lý tin tức - Kafka realtime")
        self.geometry("860x640")

        self.api = NewsApi()
        self.realtime = RealtimeClient(config.STREAM_URL)

        notebook = ttk.Notebook(self)
        notebook.pack(fill="both", expand=True)

        live = LivePanel(notebook, self.realtime, show_toast=True)
        notebook.add(live, text="Tin mới")

        articles = ArticleTab(notebook, self.api)
        notebook.add(articles, text="Bài viết")

        categories = SimpleCrudTab(
            notebook,
            self.api,
            "categories",
            [("id", "ID", 60), ("name", "Tên chuyên mục", 300)],
            [("name", "Tên chuyên mục")],
        )
        notebook.add(categories, text="Chuyên mục")

        authors = SimpleCrudTab(
            notebook,
            self.api,
            "authors",
            [("id", "ID", 60), ("name", "Tên tác giả", 300)],
            [("name", "Tên tác giả")],
        )
        notebook.add(authors, text="Tác giả")

        menubar = tk.Menu(self)
        window_menu = tk.Menu(menubar, tearoff=False)
        window_menu.add_command(label="Mở cửa sổ tin mới", command=self.open_live_window)
        menubar.add_cascade(label="Cửa sổ", menu=window_menu)
        self.config(menu=menubar)

        self.realtime.start()
        self._pump()
        self.protocol("WM_DELETE_WINDOW", self._close)

    def _pump(self):
        self.realtime.pump()
        self.after(150, self._pump)

    def open_live_window(self):
        win = tk.Toplevel(self)
        win.title("Tin mới realtime")
        panel = LivePanel(win, self.realtime, show_toast=False)
        panel.pack(fill="both", expand=True)

    def _close(self):
        self.realtime.stop()
        self.destroy()


if __name__ == "__main__":
    App().mainloop()
