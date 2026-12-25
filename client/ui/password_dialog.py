"""Hộp thoại đổi mật khẩu của chính mình."""
import tkinter as tk
from tkinter import ttk


class PasswordDialog(tk.Toplevel):
    def __init__(self, parent, on_submit):
        """on_submit(current, new, on_error): gửi yêu cầu; tự đóng hộp thoại khi thành công."""
        super().__init__(parent)
        self.title("Đổi mật khẩu")
        self.resizable(False, False)
        self.on_submit = on_submit

        box = ttk.Frame(self, padding=16)
        box.pack()
        self.entries = []
        for row, label in enumerate(
                ("Mật khẩu hiện tại:", "Mật khẩu mới:", "Nhập lại mật khẩu mới:")):
            ttk.Label(box, text=label).grid(row=row, column=0, sticky="w", pady=4)
            entry = ttk.Entry(box, width=28, show="*")
            entry.grid(row=row, column=1, padx=(8, 0), pady=4)
            self.entries.append(entry)
        self.message_var = tk.StringVar(value="Các máy khác đang đăng nhập sẽ bị đăng xuất.")
        ttk.Label(box, textvariable=self.message_var, wraplength=340).grid(
            row=3, column=0, columnspan=2, sticky="w", pady=(6, 0))
        self.submit_button = ttk.Button(box, text="Đổi mật khẩu", command=self._submit)
        self.submit_button.grid(row=4, column=0, columnspan=2, sticky="e", pady=(12, 0))
        self.entries[-1].bind("<Return>", lambda _event: self.submit_button.invoke())
        self.entries[0].focus_set()

    def _submit(self):
        current, new, repeated = (entry.get() for entry in self.entries)
        if new != repeated:
            self.message_var.set("Hai lần nhập mật khẩu mới không khớp.")
            return
        self.submit_button.state(["disabled"])
        self.on_submit(current, new, self._failed)

    def _failed(self, exc):
        if self.winfo_exists():
            self.submit_button.state(["!disabled"])
            self.message_var.set(str(exc))
