"""Tab CRUD dùng chung cho Chuyên mục và Tác giả (bảng + form Thêm/Sửa/Xoá)."""
import tkinter as tk
from tkinter import messagebox, ttk


class SimpleCrudTab(ttk.Frame):
    def __init__(self, parent, api, tasks, resource, columns, fields, on_changed=None):
        """
        columns: [(key, tiêu đề, độ rộng)]   - các cột của bảng
        fields:  [(key, nhãn)]               - các ô nhập trong form
        on_changed: hàm gọi sau khi thêm/sửa/xoá (để tab khác tải lại combobox)
        """
        super().__init__(parent, padding=8)
        self.api, self.tasks, self.resource = api, tasks, resource
        self.columns, self.fields = columns, fields
        self.on_changed = on_changed
        self.selected_id = None

        self.status_var = tk.StringVar(value="Đang tải...")
        ttk.Label(self, textvariable=self.status_var).pack(anchor="w")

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
        self.write_buttons = []
        for text, cmd in [("Thêm mới", self.add), ("Cập nhật", self.update),
                          ("Xoá", self.delete), ("Làm mới", self.refresh)]:
            button = ttk.Button(buttons, text=text, command=cmd)
            button.pack(side="left", padx=3)
            if cmd != self.refresh:
                self.write_buttons.append(button)

        # Dành chỗ cho nút và form trước; cửa sổ thấp thì bảng co lại.
        for widget in (buttons, form):
            widget.pack_configure(side="bottom", before=self.tree)

        self.reload()

    def refresh(self):
        """Làm mới theo yêu cầu người dùng: xóa form rồi tải lại."""
        self.clear_form()
        self.reload()

    def reload(self):
        """Tải lại bảng, giữ nguyên nội dung đang nhập."""
        self.tasks.run(
            lambda: self.api.list(self.resource),
            self._show_rows,
            lambda exc: self.status_var.set(f"Lỗi tải dữ liệu: {exc}"))

    def _show_rows(self, rows):
        self.status_var.set("" if rows else "Chưa có dữ liệu.")
        selected = self.tree.selection()
        self.tree.delete(*self.tree.get_children())
        for row in rows:
            self.tree.insert("", "end", iid=str(row["id"]),
                             values=[row.get(c[0]) or "" for c in self.columns])
        self.tree.selection_set([item for item in selected if self.tree.exists(item)])

    def _on_select(self, _event):
        sel = self.tree.selection()
        if not sel:
            return
        # Bảng vừa tải lại và chọn lại đúng dòng cũ: không ghi đè nội dung đang sửa.
        if self.selected_id == int(sel[0]):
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
        self._set_writing(True)

        def done(_result):
            self._set_writing(False)
            self.refresh()
            if self.on_changed:
                self.on_changed()

        def failed(exc):
            self._set_writing(False)
            messagebox.showerror("Lỗi", str(exc))

        self.tasks.run(action, done, failed)

    def _set_writing(self, writing):
        for button in self.write_buttons:
            button.state(["disabled" if writing else "!disabled"])

    def add(self):
        data = self._form_data()
        self._run(lambda: self.api.create(self.resource, data))

    def update(self):
        if self.selected_id is None:
            messagebox.showinfo("Thông báo", "Hãy chọn một dòng trong bảng để cập nhật.")
            return
        item_id, data = self.selected_id, self._form_data()
        self._run(lambda: self.api.update(self.resource, item_id, data))

    def delete(self):
        if self.selected_id is None:
            messagebox.showinfo("Thông báo", "Hãy chọn một dòng trong bảng để xoá.")
            return
        item_id = self.selected_id
        if messagebox.askyesno("Xác nhận", "Bạn chắc chắn muốn xoá?"):
            self._run(lambda: self.api.delete(self.resource, item_id))
