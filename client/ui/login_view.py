"""Màn hình đăng nhập."""
import tkinter as tk
from tkinter import ttk

from background import TaskRunner


class LoginView(ttk.Frame):
    def __init__(self, parent, api, on_login, message=""):
        """on_login: hàm nhận phản hồi đăng nhập {token, user}. message: lý do phải đăng nhập lại."""
        super().__init__(parent)
        self.api, self.on_login = api, on_login
        self.tasks = TaskRunner()

        box = ttk.Frame(self, padding=20)
        box.place(relx=0.5, rely=0.4, anchor="center")
        ttk.Label(box, text="Quản lý tin tức", font=("TkDefaultFont", 16, "bold")).grid(
            row=0, column=0, columnspan=2, pady=(0, 16))
        ttk.Label(box, text="Tên đăng nhập:").grid(row=1, column=0, sticky="w", pady=5)
        self.username_entry = ttk.Entry(box, width=28)
        self.username_entry.grid(row=1, column=1, padx=(8, 0), pady=5)
        ttk.Label(box, text="Mật khẩu:").grid(row=2, column=0, sticky="w", pady=5)
        self.password_entry = ttk.Entry(box, width=28, show="*")
        self.password_entry.grid(row=2, column=1, padx=(8, 0), pady=5)
        self.login_button = ttk.Button(box, text="Đăng nhập", command=self.login)
        self.login_button.grid(row=3, column=0, columnspan=2, sticky="ew", pady=(12, 0))
        self.message_var = tk.StringVar(value=message)
        ttk.Label(box, textvariable=self.message_var, wraplength=320).grid(
            row=4, column=0, columnspan=2, pady=(12, 0))

        self.username_entry.bind("<Return>", lambda _event: self.password_entry.focus_set())
        self.password_entry.bind("<Return>", lambda _event: self.login_button.invoke())
        self.username_entry.focus_set()
        self._pump()

    def login(self):
        username, password = self.username_entry.get().strip(), self.password_entry.get()
        if not username or not password:
            self.message_var.set("Vui lòng nhập tên đăng nhập và mật khẩu.")
            return
        self.login_button.state(["disabled"])
        self.message_var.set("Đang đăng nhập...")
        self.tasks.run(lambda: self.api.login(username, password), self.on_login, self._failed)

    def _failed(self, exc):
        self.login_button.state(["!disabled"])
        self.password_entry.delete(0, tk.END)
        self.password_entry.focus_set()
        self.message_var.set(str(exc))

    def _pump(self):
        self._pump_id = self.after(100, self._pump)
        self.tasks.pump()

    def destroy(self):
        self.after_cancel(self._pump_id)
        self.tasks.stop()
        super().destroy()
