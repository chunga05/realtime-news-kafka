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

        # TODO: tạo ttk.Notebook với các tab: Tin mới (LivePanel), Bài viết (ArticleTab),
        #       Chuyên mục, Tác giả (SimpleCrudTab)
        # TODO: menu "Cửa sổ" > "Mở cửa sổ tin mới" -> self.open_live_window
        # TODO: self.realtime.start() và gọi self._pump() định kỳ bằng self.after(...)
        # TODO: protocol("WM_DELETE_WINDOW") -> self._close

    def _pump(self):
        # TODO: self.realtime.pump() rồi tự lên lịch gọi lại
        pass

    def open_live_window(self):
        # TODO: tk.Toplevel chứa một LivePanel
        pass

    def _close(self):
        # TODO: dừng realtime rồi destroy()
        pass


if __name__ == "__main__":
    App().mainloop()
