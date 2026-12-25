"""Ứng dụng Tkinter: CRUD tin tức + nhận tin mới realtime.

Chạy:  python main.py   (chạy nhiều lần = nhiều máy khách)
"""
import tkinter as tk
from tkinter import ttk

import config
from api import NewsApi
from realtime import RealtimeClient
from ui.article_tab import ArticleTab
from ui.dashboard_tab import DashboardTab
from ui.event_monitor import EventMonitor
from ui.live_ticker import LiveTicker
from ui.simple_crud_tab import SimpleCrudTab


class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Quản lý tin tức - Kafka realtime")
        self.geometry("1040x700")
        self.theme = config.load_theme()
        self._apply_theme(self.theme)

        self.api = NewsApi()
        self.realtime = RealtimeClient(config.STREAM_URL)
        self.unread_count = 0

        ticker = LiveTicker(self)
        ticker.pack(fill="x", padx=8, pady=(6, 2))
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

        dashboard = DashboardTab(notebook, self.api, self.realtime)
        notebook.add(dashboard, text="Dashboard")

        articles = ArticleTab(notebook, self.api)
        notebook.add(articles, text="Bài viết")

        categories = SimpleCrudTab(
            notebook,
            self.api,
            "categories",
            [("id", "ID", 60), ("name", "Tên chuyên mục", 250),
             ("description", "Mô tả", 400)],
            [("name", "Tên chuyên mục"), ("description", "Mô tả")],
            on_changed=articles.reload_lookups,
        )
        notebook.add(categories, text="Chuyên mục")

        authors = SimpleCrudTab(
            notebook,
            self.api,
            "authors",
            [("id", "ID", 60), ("name", "Tên tác giả", 300),
             ("email", "Email", 300)],
            [("name", "Tên tác giả"), ("email", "Email")],
            on_changed=articles.reload_lookups,
        )
        notebook.add(authors, text="Tác giả")

        self.bind("<Control-l>", lambda _event: self.set_theme("light"))
        self.bind("<Control-d>", lambda _event: self.set_theme("dark"))
        self.bind("<Control-r>", lambda _event: self.event_generate("<<AppRefresh>>"))
        self.bind("<<AppRefresh>>", lambda _event: self._refresh_current_tab())

        self.realtime.subscribe(self._on_realtime_event, self._on_realtime_status)
        notebook.bind("<<NotebookTabChanged>>", self._on_tab_changed)
        self.realtime.start()
        self._pump()
        self.protocol("WM_DELETE_WINDOW", self._close)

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

    def _refresh_current_tab(self):
        tab = self.nametowidget(self.notebook.select())
        refresh = getattr(tab, "refresh", None)
        if callable(refresh):
            refresh()

    def _on_realtime_event(self, event):
        self.ticker.set_event(event, self.realtime.last_event_at)
        self.event_monitor.add_event(event)
        if self.notebook.select() != str(self.live_tab):
            self.unread_count += 1
            self.notebook.tab(
                self.live_tab,
                text=f"Event Monitor ({self.unread_count})")
        self._show_toast(event)

    def _on_realtime_status(self, status):
        self.ticker.set_status(status, self.realtime.reconnect_count)

    def _on_tab_changed(self, _event):
        if self.notebook.select() == str(self.live_tab):
            self.unread_count = 0
            self.notebook.tab(self.live_tab, text="Event Monitor")

    def _show_toast(self, event):
        article = event.get("article") or {}
        title = article.get("title") or f"Bài viết #{event.get('articleId', '')}"
        toast = tk.Toplevel(self)
        toast.overrideredirect(True)
        toast.attributes("-topmost", True)
        width, height = 320, 70
        self.update_idletasks()
        x = self.winfo_screenwidth() - width - 20
        y = self.winfo_screenheight() - height - 50
        toast.geometry(f"{width}x{height}+{x}+{y}")
        ttk.Label(
            toast,
            text=event.get("eventType") or "Realtime",
            font=("TkDefaultFont", 9, "bold"),
        ).pack(anchor="w", padx=12, pady=(10, 2))
        ttk.Label(toast, text=str(title), wraplength=296).pack(anchor="w", padx=12)
        toast.after(3000, toast.destroy)

    def _pump(self):
        self.realtime.pump()
        self.after(150, self._pump)

    def _close(self):
        self.realtime.unsubscribe(self._on_realtime_event, self._on_realtime_status)
        self.realtime.stop()
        self.destroy()


if __name__ == "__main__":
    App().mainloop()
