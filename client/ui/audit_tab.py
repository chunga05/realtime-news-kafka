"""Tab nhật ký thao tác (chỉ ADMIN)."""
import tkinter as tk
from tkinter import ttk

from articles import format_datetime

ACTION_LABELS = {
    "LOGIN": "Đăng nhập",
    "LOGIN_FAILED": "Đăng nhập thất bại",
    "PASSWORD_CHANGED": "Đổi mật khẩu",
    "USER_CREATED": "Tạo tài khoản",
    "USER_UPDATED": "Đổi quyền tài khoản",
    "USER_PASSWORD_RESET": "Đặt lại mật khẩu",
    "ARTICLE_CREATED": "Tạo bài viết",
    "ARTICLE_UPDATED": "Sửa bài viết",
    "ARTICLE_PUBLISHED": "Đăng bài viết",
    "ARTICLE_SCHEDULED": "Hẹn giờ đăng",
    "ARTICLE_UNSCHEDULED": "Hủy hẹn giờ",
    "ARTICLE_ARCHIVED": "Lưu trữ bài viết",
    "ARTICLE_TRASHED": "Chuyển vào thùng rác",
    "ARTICLE_RESTORED": "Khôi phục từ thùng rác",
    "ARTICLE_PURGED": "Xóa vĩnh viễn",
    "ARTICLE_REVISION_RESTORED": "Khôi phục phiên bản cũ",
    "CATEGORY_CREATED": "Tạo chuyên mục",
    "CATEGORY_UPDATED": "Sửa chuyên mục",
    "CATEGORY_DELETED": "Xóa chuyên mục",
    "AUTHOR_CREATED": "Tạo tác giả",
    "AUTHOR_UPDATED": "Sửa tác giả",
    "AUTHOR_DELETED": "Xóa tác giả",
}


class AuditTab(ttk.Frame):
    def __init__(self, parent, api, tasks):
        super().__init__(parent, padding=8)
        self.api, self.tasks = api, tasks
        self.page, self.total_pages = 0, 0
        self._username = None

        filters = ttk.Frame(self)
        filters.pack(fill="x", pady=(0, 8))
        ttk.Label(filters, text="Tên đăng nhập:").pack(side="left")
        self.username_entry = ttk.Entry(filters, width=24)
        self.username_entry.pack(side="left", padx=(4, 12))
        self.username_entry.bind("<Return>", lambda _event: self.search())
        ttk.Button(filters, text="Tìm", command=self.search).pack(side="left")
        self.status_var = tk.StringVar(value="Đang tải...")
        ttk.Label(filters, textvariable=self.status_var).pack(side="left", padx=12)

        paging = ttk.Frame(self)
        paging.pack(side="bottom", fill="x", pady=(8, 0))
        self.prev_button = ttk.Button(
            paging, text="< Trước", command=lambda: self._load(self.page - 1))
        self.prev_button.pack(side="left", padx=5)
        self.page_var = tk.StringVar()
        ttk.Label(paging, textvariable=self.page_var).pack(side="left", padx=5)
        self.next_button = ttk.Button(
            paging, text="Sau >", command=lambda: self._load(self.page + 1))
        self.next_button.pack(side="left", padx=5)
        ttk.Button(paging, text="Làm mới", command=self.refresh).pack(side="right", padx=5)

        columns = ("time", "username", "action", "target", "detail")
        self.tree = ttk.Treeview(self, columns=columns, show="headings")
        for key, title, width in (
            ("time", "Thời gian", 140), ("username", "Tài khoản", 130),
            ("action", "Thao tác", 180), ("target", "ID", 60), ("detail", "Chi tiết", 380),
        ):
            self.tree.heading(key, text=title)
            self.tree.column(key, width=width, anchor="w")
        self.tree.pack(fill="both", expand=True)
        self.reload()

    def search(self):
        self._username = self.username_entry.get().strip() or None
        self._load(0)

    def refresh(self):
        self.search()

    def reload(self):
        self._load(self.page)

    def _load(self, page):
        username = self._username
        self.tasks.run(
            lambda: self.api.audit_logs(username=username, page=page),
            self._show,
            lambda exc: self.status_var.set(f"Lỗi tải dữ liệu: {exc}"))

    def _show(self, data):
        self.page, self.total_pages = data["page"], data["totalPages"]
        self.status_var.set("" if data["items"] else "Không có dữ liệu.")
        self.page_var.set(
            f"Trang {self.page + 1}/{max(self.total_pages, 1)} ({data['totalElements']} dòng)")
        self.prev_button.state(["!disabled" if self.page > 0 else "disabled"])
        self.next_button.state(
            ["!disabled" if self.page + 1 < self.total_pages else "disabled"])
        self.tree.delete(*self.tree.get_children())
        for row in data["items"]:
            self.tree.insert("", "end", values=(
                format_datetime(row["createdAt"]), row["username"],
                ACTION_LABELS.get(row["action"], row["action"]),
                row["targetId"] or "", row["detail"] or ""))
