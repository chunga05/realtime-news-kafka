"""Tab quản lý tài khoản (chỉ ADMIN)."""
import tkinter as tk
from tkinter import messagebox, ttk

from articles import format_datetime

ROLES = ("VIEWER", "EDITOR", "ADMIN")


class UsersTab(ttk.Frame):
    def __init__(self, parent, api, tasks):
        super().__init__(parent, padding=8)
        self.api, self.tasks = api, tasks
        self.users = {}
        self.selected_id = None

        self.status_var = tk.StringVar(value="Đang tải...")
        ttk.Label(self, textvariable=self.status_var).pack(anchor="w")

        # Dành chỗ cho nút và form trước; cửa sổ thấp thì bảng co lại.
        buttons = ttk.Frame(self)
        buttons.pack(side="bottom", fill="x", pady=8)
        self.create_button = ttk.Button(buttons, text="Tạo tài khoản", command=self.create)
        self.update_button = ttk.Button(buttons, text="Lưu quyền", command=self.save)
        self.reset_button = ttk.Button(
            buttons, text="Đặt lại mật khẩu", command=self.reset_password)
        for button in (self.create_button, self.update_button, self.reset_button,
                       ttk.Button(buttons, text="Làm mới", command=self.refresh)):
            button.pack(side="left", padx=3)

        form = ttk.LabelFrame(self, text="Thông tin tài khoản", padding=8)
        form.pack(side="bottom", fill="x", pady=(8, 0))
        ttk.Label(form, text="Tên đăng nhập:").grid(row=0, column=0, sticky="w", pady=2)
        self.username_entry = ttk.Entry(form, width=30)
        self.username_entry.grid(row=0, column=1, sticky="w", padx=6, pady=2)
        ttk.Label(form, text="Mật khẩu mới:").grid(row=1, column=0, sticky="w", pady=2)
        self.password_entry = ttk.Entry(form, width=30, show="*")
        self.password_entry.grid(row=1, column=1, sticky="w", padx=6, pady=2)
        ttk.Label(form, text="Vai trò:").grid(row=0, column=2, sticky="w", padx=(20, 0), pady=2)
        self.role_combo = ttk.Combobox(form, state="readonly", width=12, values=ROLES)
        self.role_combo.grid(row=0, column=3, sticky="w", padx=6, pady=2)
        self.enabled_var = tk.BooleanVar(value=True)
        self.enabled_check = ttk.Checkbutton(
            form, text="Cho phép đăng nhập", variable=self.enabled_var)
        self.enabled_check.grid(row=1, column=3, sticky="w", padx=6, pady=2)

        columns = ("id", "username", "role", "enabled", "createdAt")
        self.tree = ttk.Treeview(self, columns=columns, show="headings", selectmode="browse")
        for key, title, width in (
            ("id", "ID", 60), ("username", "Tên đăng nhập", 240), ("role", "Vai trò", 120),
            ("enabled", "Trạng thái", 140), ("createdAt", "Ngày tạo", 160),
        ):
            self.tree.heading(key, text=title)
            self.tree.column(key, width=width, anchor="w")
        self.tree.pack(fill="both", expand=True)
        self.tree.bind("<<TreeviewSelect>>", self._on_select)

        self._clear_form()
        self.reload()

    def refresh(self):
        self._clear_form()
        self.reload()

    def reload(self):
        self.tasks.run(
            lambda: self.api.list("users"),
            self._show_users,
            lambda exc: self.status_var.set(f"Lỗi tải dữ liệu: {exc}"))

    def _show_users(self, users):
        self.status_var.set("")
        self.users = {user["id"]: user for user in users}
        self.tree.delete(*self.tree.get_children())
        for user in users:
            self.tree.insert("", "end", iid=str(user["id"]), values=(
                user["id"], user["username"], user["role"],
                "Hoạt động" if user["enabled"] else "Đã khóa",
                format_datetime(user["createdAt"])))
        if self.selected_id in self.users:
            self.tree.selection_set(str(self.selected_id))

    def _on_select(self, _event):
        selection = self.tree.selection()
        # Bảng vừa tải lại và chọn lại đúng dòng cũ: không ghi đè nội dung đang sửa.
        if not selection or int(selection[0]) == self.selected_id:
            return
        user = self.users[int(selection[0])]
        self._clear_form()
        self.selected_id = user["id"]
        self.username_entry.insert(0, user["username"])
        # Tên đăng nhập không đổi được sau khi tạo.
        self.username_entry.state(["disabled"])
        self.role_combo.set(user["role"])
        self.enabled_var.set(user["enabled"])
        self._set_writing(False)

    def _clear_form(self):
        self.selected_id = None
        self.username_entry.state(["!disabled"])
        self.username_entry.delete(0, tk.END)
        self.password_entry.delete(0, tk.END)
        self.role_combo.set("VIEWER")
        self.enabled_var.set(True)
        self._set_writing(False)

    def _set_writing(self, writing):
        selected = self.selected_id is not None
        self.create_button.state(["disabled" if writing or selected else "!disabled"])
        self.enabled_check.state(["!disabled" if selected else "disabled"])
        for button in (self.update_button, self.reset_button):
            button.state(["!disabled" if selected and not writing else "disabled"])

    def _run(self, work, message):
        self._set_writing(True)

        def done(_result):
            self.refresh()
            self.tree.selection_set([])
            messagebox.showinfo("Thành công", message)

        def failed(exc):
            self._set_writing(False)
            messagebox.showerror("Lỗi", str(exc))

        self.tasks.run(work, done, failed)

    def create(self):
        data = {
            "username": self.username_entry.get().strip(),
            "password": self.password_entry.get(),
            "role": self.role_combo.get(),
        }
        self._run(lambda: self.api.create("users", data), "Đã tạo tài khoản!")

    def save(self):
        user_id = self.selected_id
        data = {"role": self.role_combo.get(), "enabled": self.enabled_var.get()}
        self._run(lambda: self.api.update("users", user_id, data),
                  "Đã lưu quyền! Người dùng này phải đăng nhập lại.")

    def reset_password(self):
        user_id, password = self.selected_id, self.password_entry.get()
        if not password:
            messagebox.showwarning("Thông báo", "Vui lòng nhập mật khẩu mới!")
            return
        name = self.users[user_id]["username"]
        if messagebox.askyesno("Xác nhận", f'Đặt lại mật khẩu của "{name}"?'):
            self._run(lambda: self.api.reset_password(user_id, password),
                      "Đã đặt lại mật khẩu! Người dùng này phải đăng nhập lại.")
