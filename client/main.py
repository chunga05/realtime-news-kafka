"""Ứng dụng Tkinter: quản lý tin tức + nhận tin mới realtime.

Chạy:  python main.py   (chạy nhiều lần = nhiều máy khách)
"""
import tkinter as tk
from tkinter import ttk

import config
from api import NewsApi
from ui.login_view import LoginView
from ui.main_view import MainView


class App(tk.Tk):
    """Cửa sổ gốc: giữ theme và chuyển giữa màn hình đăng nhập với màn hình chính."""

    def __init__(self):
        super().__init__()
        self.title("Quản lý tin tức - Kafka realtime")
        self.geometry("1040x700")
        self.theme = config.load_theme()
        self._apply_theme(self.theme)
        self.login_view = None
        self.view = None

        self.bind("<Control-l>", lambda _event: self.set_theme("light"))
        self.bind("<Control-d>", lambda _event: self.set_theme("dark"))
        self.bind("<Control-r>", lambda _event: self._refresh())
        self.protocol("WM_DELETE_WINDOW", self._close)
        self.show_login()

    def show_login(self, message=""):
        self.login_view = LoginView(self, NewsApi(), self._on_login, message)
        self.login_view.pack(fill="both", expand=True)

    def _on_login(self, session):
        self.login_view.destroy()
        self.login_view = None
        if self.view is not None:
            if self.view.user == session["user"]:
                # Cùng người đăng nhập lại sau khi hết phiên: giữ nguyên bài đang soạn.
                self.view.resume(session["token"])
                self.view.pack(fill="both", expand=True)
                return
            self._destroy_view()
        self.view = MainView(self, session, self.logout, self._on_session_expired)
        self.view.pack(fill="both", expand=True)

    def logout(self):
        self._destroy_view()
        self.show_login()

    def _on_session_expired(self):
        if self.login_view is not None:
            return
        self._close_dialogs()
        self.view.pack_forget()
        self.show_login("Phiên đăng nhập đã kết thúc. Hãy đăng nhập lại; "
                        "nội dung đang soạn vẫn được giữ.")

    def _destroy_view(self):
        self._close_dialogs()
        self.view.destroy()
        self.view = None

    def _close_dialogs(self):
        for window in self.winfo_children():
            if isinstance(window, tk.Toplevel):
                window.destroy()

    def _refresh(self):
        if self.view is not None and self.login_view is None:
            self.view.refresh_current_tab()

    def _apply_theme(self, theme):
        style = ttk.Style(self)
        try:
            style.theme_use("clam")
        except tk.TclError:
            pass
        if theme == "dark":
            colors = ("#202124", "#303134", "#e8eaed", "#5f6368")
        else:
            colors = ("#f4f6f8", "#ffffff", "#202124", "#dadce0")
        background, field, foreground, border = colors
        self.configure(background=background)
        style.configure(".", background=background, foreground=foreground)
        style.configure("TFrame", background=background)
        style.configure("TNotebook", background=background, borderwidth=0)
        style.configure("TNotebook.Tab", background=border, foreground=foreground,
                        padding=(10, 5))
        style.map("TNotebook.Tab", background=[("selected", field)])
        style.configure("TEntry", fieldbackground=field, foreground=foreground)
        style.configure("TCombobox", fieldbackground=field, foreground=foreground)
        style.configure("Treeview", background=field, foreground=foreground,
                        fieldbackground=field)

    def set_theme(self, theme):
        self.theme = theme
        config.save_theme(theme)
        self._apply_theme(theme)

    def _close(self):
        if self.view is not None:
            self._destroy_view()
        self.destroy()


if __name__ == "__main__":
    App().mainloop()
