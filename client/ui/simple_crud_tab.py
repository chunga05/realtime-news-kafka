"""Tab CRUD dùng chung cho Chuyên mục và Tác giả (bảng + form)."""
import tkinter as tk
from tkinter import messagebox, ttk

from api import ApiError


class SimpleCrudTab(ttk.Frame):
    def __init__(self, parent, api, resource, columns, fields, on_changed=None):
        """
        columns: [(key, tiêu đề, độ rộng)]  - các cột của bảng
        fields:  [(key, nhãn)]              - các ô nhập trong form
        on_changed: hàm gọi sau khi thêm/sửa/xoá
        """
        super().__init__(parent, padding=8)
        self.api, self.resource = api, resource
        self.columns, self.fields = columns, fields
        self.on_changed = on_changed
        self.selected_id = None

        # TODO: tạo ttk.Treeview (bảng), các ô Entry theo fields, và các nút
        #       Thêm / Cập nhật / Xoá / Làm mới / Xoá form
        # TODO: gọi self.refresh() để nạp dữ liệu ban đầu

    def refresh(self):
        # TODO: api.list(resource) rồi đổ dữ liệu vào bảng; bắt ApiError -> messagebox.showerror
        pass

    def clear_form(self):
        # TODO
        pass

    def add(self):
        # TODO: api.create(...)
        pass

    def update(self):
        # TODO: api.update(...) cho dòng đang chọn
        pass

    def delete(self):
        # TODO: hỏi xác nhận rồi api.delete(...)
        pass
