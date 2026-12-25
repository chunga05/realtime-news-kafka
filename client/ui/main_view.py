"""Màn hình chính sau khi đăng nhập; các tab phụ thuộc vai trò của người dùng."""
import tkinter as tk
from tkinter import messagebox, ttk

import config
from api import NewsApi
from articles import NOTIFY_EVENTS
from background import TaskRunner
from realtime import RealtimeClient
from ui.article_tab import ArticleTab
from ui.audit_tab import AuditTab
from ui.dashboard_tab import DashboardTab
from ui.event_monitor import EventMonitor
from ui.live_ticker import LiveTicker
from ui.password_dialog import PasswordDialog
from ui.simple_crud_tab import SimpleCrudTab
from ui.users_tab import UsersTab


class MainView(ttk.Frame):
    """Mỗi phiên có api, luồng nền và kết nối realtime riêng, dừng cùng với màn hình này."""

    def __init__(self, parent, session, on_logout, on_session_expired):
        super().__init__(parent)
        self.user = session["user"]
        self.on_logout, self.on_session_expired = on_logout, on_session_expired
        self.expired = False
        self.api = NewsApi()
        self.api.set_token(session["token"])
        self.tasks = TaskRunner()
        self.realtime = RealtimeClient(config.STREAM_URL, session["token"])
        self.unread_count = 0
        self._new_events = []

        header = ttk.Frame(self)
        header.pack(fill="x", padx=8, pady=(6, 2))
        # Xếp trước ticker để tiêu đề dài không đẩy mất nút tài khoản.
        self.account_button = ttk.Menubutton(
            header, text=f"{self.user['username']} ({self.user['role']})")
        menu = tk.Menu(self.account_button, tearoff=False)
        menu.add_command(label="Đổi mật khẩu...", command=self.change_password)
        menu.add_command(label="Đăng xuất", command=self._logout)
        self.account_button.configure(menu=menu)
        self.account_button.pack(side="right", padx=(12, 0))

        ticker = LiveTicker(header, on_follow=self.realtime.set_category)
        ticker.pack(side="left", fill="x", expand=True)
        self.ticker = ticker

        notebook = ttk.Notebook(self)
        notebook.pack(fill="both", expand=True)
        self.notebook = notebook

        event_monitor_tab = ttk.Frame(notebook)
        monitor = EventMonitor(event_monitor_tab)
        monitor.pack(fill="both", expand=True)
        notebook.add(event_monitor_tab, text="Event Monitor")
        self.live_tab = event_monitor_tab
        self.event_monitor = monitor

        dashboard = DashboardTab(notebook, self.api, self.tasks, self.realtime)
        notebook.add(dashboard, text="Dashboard")

        articles = ArticleTab(notebook, self.api, self.tasks, role=self.user["role"],
                              on_categories=ticker.set_categories)
        notebook.add(articles, text="Bài viết")

        self.data_tabs = [dashboard, articles]
        if self.user["role"] in ("EDITOR", "ADMIN"):
            categories = SimpleCrudTab(
                notebook,
                self.api,
                self.tasks,
                "categories",
                [("id", "ID", 60), ("name", "Tên chuyên mục", 250),
                 ("description", "Mô tả", 400)],
                [("name", "Tên chuyên mục"), ("description", "Mô tả")],
                on_changed=articles.reload,
            )
            notebook.add(categories, text="Chuyên mục")

            authors = SimpleCrudTab(
                notebook,
                self.api,
                self.tasks,
                "authors",
                [("id", "ID", 60), ("name", "Tên tác giả", 300),
                 ("email", "Email", 300)],
                [("name", "Tên tác giả"), ("email", "Email")],
                on_changed=articles.reload,
            )
            notebook.add(authors, text="Tác giả")
            self.data_tabs += [categories, authors]

        self.audit = None
        if self.user["role"] == "ADMIN":
            users = UsersTab(notebook, self.api, self.tasks)
            notebook.add(users, text="Tài khoản")
            self.audit = AuditTab(notebook, self.api, self.tasks)
            notebook.add(self.audit, text="Nhật ký")
            self.data_tabs += [users, self.audit]

        self.dashboard, self.articles = dashboard, articles

        self.realtime.subscribe(self._on_realtime_event, self._on_realtime_status)
        notebook.bind("<<NotebookTabChanged>>", self._on_tab_changed)
        self.realtime.start()
        self._pump()

    def change_password(self):
        def submit(current, new, on_error):
            self.tasks.run(lambda: self.api.change_password(current, new), done, on_error)

        def done(session):
            self._use_token(session["token"])
            if dialog.winfo_exists():
                dialog.destroy()
            messagebox.showinfo("Thành công", "Đã đổi mật khẩu!")

        dialog = PasswordDialog(self.winfo_toplevel(), submit)

    def _logout(self):
        if messagebox.askyesno(
                "Đăng xuất", "Đăng xuất? Nội dung chưa lưu sẽ mất."):
            self.on_logout()

    def _use_token(self, token):
        self.api.set_token(token)
        self.realtime.token = token
        self.realtime.start()

    def resume(self, token):
        """Tiếp tục sau khi cùng người dùng đăng nhập lại."""
        self.expired = False
        self._use_token(token)

    def _expire(self):
        if not self.expired:
            self.expired = True
            self.realtime.stop()
            self.on_session_expired()

    def refresh_current_tab(self):
        tab = self.nametowidget(self.notebook.select())
        refresh = getattr(tab, "refresh", None)
        if callable(refresh):
            refresh()

    def _on_realtime_event(self, event):
        self.ticker.set_received(self.realtime.last_event_at)
        # ARTICLE_CHANGED: bài chưa công khai có thay đổi, chỉ cần làm mới danh sách.
        if event.get("eventType") != "ARTICLE_CHANGED":
            self.event_monitor.add_event(event)
        if event.get("eventType") in NOTIFY_EVENTS:
            self.ticker.set_event(event)
            if self.notebook.select() != str(self.live_tab):
                self.unread_count += 1
                self.notebook.tab(
                    self.live_tab,
                    text=f"Event Monitor ({self.unread_count})")
        # Gom các event đến dồn dập (vd. khi được gửi bù) thành một lần xử lý.
        self._new_events.append(event)
        if len(self._new_events) == 1:
            self.after(300, self._handle_new_events)

    def _handle_new_events(self):
        events, self._new_events = self._new_events, []
        self.dashboard.reload()
        self.articles.reload()
        news = [e for e in events if e.get("eventType") in NOTIFY_EVENTS]
        if news:
            self._show_toast(news)

    def _on_realtime_status(self, status):
        if status == RealtimeClient.UNAUTHORIZED:
            self._expire()
            return
        self.ticker.set_status(status, self.realtime.reconnect_count)
        self.dashboard.set_connection(status)
        if status == RealtimeClient.CONNECTED:
            # Dữ liệu có thể đã đổi trong lúc mất kết nối.
            for tab in self.data_tabs:
                tab.reload()

    def _on_tab_changed(self, _event):
        if self.notebook.select() == str(self.live_tab):
            self.unread_count = 0
            self.notebook.tab(self.live_tab, text="Event Monitor")
        elif self.audit is not None and self.notebook.select() == str(self.audit):
            self.audit.reload()

    def _show_toast(self, events):
        # Nhiều tin cùng lúc thì ưu tiên hiện tin nóng.
        breaking = [e for e in events if (e.get("article") or {}).get("breaking")]
        event = (breaking or events)[-1]
        article = event.get("article") or {}
        title = article.get("title") or f"Bài viết #{event.get('articleId', '')}"
        heading = "TIN NÓNG" if breaking else "Tin mới"
        if len(events) > 1:
            heading += f" ({len(events)} tin)"
        toast = tk.Toplevel(self.winfo_toplevel())
        toast.overrideredirect(True)
        toast.attributes("-topmost", True)
        width, height = 320, 70
        self.update_idletasks()
        x = self.winfo_screenwidth() - width - 20
        y = self.winfo_screenheight() - height - 50
        toast.geometry(f"{width}x{height}+{x}+{y}")
        colors = {"background": "#b00020", "foreground": "#ffffff"} if breaking else {}
        if breaking:
            toast.configure(background=colors["background"])
        ttk.Label(
            toast,
            text=heading,
            font=("TkDefaultFont", 9, "bold"),
            **colors,
        ).pack(anchor="w", padx=12, pady=(10, 2))
        ttk.Label(toast, text=str(title), wraplength=296, **colors).pack(anchor="w", padx=12)
        toast.after(8000 if breaking else 3000, toast.destroy)

    def _pump(self):
        # Hẹn lần sau trước, để hộp thoại mở trong callback không chặn tin realtime.
        self._pump_id = self.after(150, self._pump)
        self.realtime.pump()
        self.tasks.pump()
        if self.api.session_expired:
            self._expire()

    def destroy(self):
        self.after_cancel(self._pump_id)
        self.realtime.stop()
        self.tasks.stop()
        super().destroy()
