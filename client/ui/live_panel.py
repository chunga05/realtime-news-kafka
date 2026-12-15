"""Bảng "Tin mới" theo thời gian thực. Dùng được trong tab hoặc cửa sổ riêng."""
import tkinter as tk
from tkinter import ttk


class LivePanel(ttk.Frame):
    def __init__(self, parent, realtime, show_toast=True):
        super().__init__(parent, padding=8)
        self.realtime = realtime
        self.show_toast = show_toast

        # TODO: nhãn trạng thái kết nối + bảng Treeview (giờ nhận, tiêu đề, chuyên mục, tác giả)
        # TODO: realtime.subscribe(self.on_news, <hàm cập nhật trạng thái>)
        # TODO: khi widget bị huỷ (<Destroy>) -> realtime.unsubscribe(...)

    def on_news(self, event: dict):
        # TODO: thêm tin mới lên đầu bảng; nếu show_toast thì hiện thông báo nhỏ
        pass
