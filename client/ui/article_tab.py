"""Tab CRUD bài viết (chọn chuyên mục, tác giả bằng Combobox)."""
import tkinter as tk
from tkinter import messagebox, ttk

from api import ApiError


class ArticleTab(ttk.Frame):
    def __init__(self, parent, api):
        super().__init__(parent, padding=8)
        self.api = api
        self.selected_id = None
        self.category_map, self.author_map = {}, {}  # "tên" -> id

        # TODO: bảng bài viết (Treeview), form: tiêu đề (Entry), chuyên mục + tác giả (Combobox),
        #       nội dung (Text), các nút Đăng bài / Cập nhật / Xoá / Làm mới
        # TODO: gọi self.load_lookups() rồi self.refresh()

    def load_lookups(self):
        # TODO: nạp danh sách chuyên mục, tác giả cho 2 Combobox
        pass

    def refresh(self, keep_form=False):
        # TODO: tải lại bảng. keep_form=True: không xoá nội dung người dùng đang nhập
        #       (dùng khi có tin mới đến từ máy khác)
        pass

    def clear_form(self):
        # TODO
        pass

    def add(self):
        # TODO: api.create("articles", {...})  -> backend sẽ gửi message lên Kafka
        pass

    def update(self):
        # TODO
        pass

    def delete(self):
        # TODO
        pass
