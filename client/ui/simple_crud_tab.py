"""Tab CRUD dùng chung cho Chuyên mục và Tác giả (bảng + form Thêm/Sửa/Xoá)."""
import tkinter as tk
from tkinter import messagebox, ttk

from api import ApiError


class SimpleCrudTab(ttk.Frame):
    def __init__(self, parent, api, resource, columns, fields, on_changed=None):
        """
        columns: [(key, tiêu đề, độ rộng)]   - các cột của bảng
        fields:  [(key, nhãn)]               - các ô nhập trong form
        on_changed: hàm gọi sau khi thêm/sửa/xoá (để tab khác tải lại combobox)
        """
        super().__init__(parent, padding=8)
        self.api, self.resource = api, resource
        self.columns, self.fields = columns, fields
        self.on_changed = on_changed
        self.selected_id = None

        self.tree = ttk.Treeview(self, columns=[c[0] for c in columns],
                                 show="headings", height=10, selectmode="browse")
        for key, title, width in columns:
            self.tree.heading(key, text=title)
            self.tree.column(key, width=width, anchor="w")
        self.tree.pack(fill="both", expand=True)
        self.tree.bind("<<TreeviewSelect>>", self._on_select)

        form = ttk.LabelFrame(self, text="Thông tin", padding=8)
        form.pack(fill="x", pady=(8, 0))
        self.entries = {}
        for i, (key, label) in enumerate(fields):
            ttk.Label(form, text=label).grid(row=i, column=0, sticky="w", pady=2)
            entry = ttk.Entry(form, width=50)
            entry.grid(row=i, column=1, sticky="we", padx=6, pady=2)
            self.entries[key] = entry
        form.columnconfigure(1, weight=1)

        buttons = ttk.Frame(self)
        buttons.pack(fill="x", pady=8)
        for text, cmd in [("Thêm mới", self.add), ("Cập nhật", self.update),
                          ("Xoá", self.delete), ("Làm mới", self.refresh)]:
            ttk.Button(buttons, text=text, command=cmd).pack(side="left", padx=3)

        # Dành chỗ cho nút và form trước; cửa sổ thấp thì bảng co lại.
        for widget in (buttons, form):
            widget.pack_configure(side="bottom", before=self.tree)

        self.refresh()

    def refresh(self):
        try:
            rows = self.api.list(self.resource)
        except ApiError as e:
            messagebox.showerror("Lỗi", str(e))
            return
        self.tree.delete(*self.tree.get_children())
        for row in rows:
            self.tree.insert("", "end", iid=str(row["id"]),
                             values=[row.get(c[0]) or "" for c in self.columns])
        self.clear_form()

    def _on_select(self, _event):
        sel = self.tree.selection()
        if not sel:
            return
        self.selected_id = int(sel[0])
        values = self.tree.item(sel[0], "values")
        keys = [c[0] for c in self.columns]
        for key, entry in self.entries.items():
            entry.delete(0, "end")
            entry.insert(0, values[keys.index(key)])

    def clear_form(self):
        self.selected_id = None
        for entry in self.entries.values():
            entry.delete(0, "end")
        self.tree.selection_remove(self.tree.selection())

    def _form_data(self):
        return {key: entry.get().strip() for key, entry in self.entries.items()}

    def _run(self, action):
        try:
            action()
        except ApiError as e:
            messagebox.showerror("Lỗi", str(e))
            return
        self.refresh()
        if self.on_changed:
            self.on_changed()

    def add(self):
        self._run(lambda: self.api.create(self.resource, self._form_data()))

    def update(self):
        if self.selected_id is None:
            messagebox.showinfo("Thông báo", "Hãy chọn một dòng trong bảng để cập nhật.")
            return
        self._run(lambda: self.api.update(self.resource, self.selected_id, self._form_data()))

    def delete(self):
        if self.selected_id is None:
            messagebox.showinfo("Thông báo", "Hãy chọn một dòng trong bảng để xoá.")
            return
        if messagebox.askyesno("Xác nhận", "Bạn chắc chắn muốn xoá?"):
            self._run(lambda: self.api.delete(self.resource, self.selected_id))
