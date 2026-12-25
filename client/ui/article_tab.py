"""Tab bài viết: soạn thảo, đăng, hẹn giờ, lưu trữ, thùng rác và lịch sử."""
import tkinter as tk
from tkinter import messagebox, ttk

from articles import (describe_status, display_title, format_datetime,
                      parse_datetime)
from ui.article_detail_window import ArticleDetailWindow
from ui.history_window import HistoryWindow

# Lựa chọn trong ô lọc trạng thái -> tham số gửi backend.
STATUS_FILTERS = {
    "Tất cả": {},
    "Nháp": {"status": "DRAFT"},
    "Đã đăng": {"status": "PUBLISHED"},
    "Lưu trữ": {"status": "ARCHIVED"},
    "Thùng rác": {"trash": True},
}


class ArticleTab(ttk.Frame):
    def __init__(self, parent, api, tasks, role="ADMIN", on_categories=None):
        """role: VIEWER chỉ đọc; EDITOR không xóa vĩnh viễn được. Backend cũng kiểm tra lại.

        on_categories: hàm nhận {nhãn: id} mỗi khi danh sách chuyên mục được tải.
        """
        super().__init__(parent, padding=8)
        self.api, self.tasks = api, tasks
        self.can_edit = role != "VIEWER"
        self.can_purge = role == "ADMIN"
        self.on_categories = on_categories
        self.article = None  # bài đang mở trong form; None là đang soạn bài mới
        self._opening_id = None  # bài vừa chọn, đang tải nội dung vào form
        self._writing = False
        self._filters = {}
        self.category_map, self.author_map = {}, {}
        self.page, self.total_pages = 0, 0
        filters = ttk.Frame(self)
        filters.pack(fill="x", pady=(0, 8))
        ttk.Label(filters, text="Từ khóa:").pack(side="left")
        self.keyword_entry = ttk.Entry(filters, width=18)
        self.keyword_entry.pack(side="left", padx=(4, 12))
        ttk.Label(filters, text="Chuyên mục:").pack(side="left")
        self.filter_category_combo = ttk.Combobox(filters, state="readonly", width=14)
        self.filter_category_combo.pack(side="left", padx=(4, 12))
        ttk.Label(filters, text="Tác giả:").pack(side="left")
        self.filter_author_combo = ttk.Combobox(filters, state="readonly", width=14)
        self.filter_author_combo.pack(side="left", padx=(4, 12))
        status_label = ttk.Label(filters, text="Trạng thái:")
        self.filter_status_combo = ttk.Combobox(
            filters, state="readonly", width=10, values=tuple(STATUS_FILTERS))
        self.filter_status_combo.set("Tất cả")
        if self.can_edit:
            status_label.pack(side="left")
            self.filter_status_combo.pack(side="left", padx=(4, 12))
        self.filter_status_combo.bind("<<ComboboxSelected>>", lambda _event: self.search())
        ttk.Button(filters, text="Tìm", command=self.search).pack(side="left")

        table_frame = ttk.LabelFrame(self,text="Danh sách bài viết", padding=8)
        table_frame.pack(fill=tk.BOTH, expand=True, pady = (0,10))
        self.status_var = tk.StringVar(value="Đang tải...")
        ttk.Label(table_frame, textvariable=self.status_var).pack(anchor="w")

        columns = ("id", "title", "status", "categoryName", "authorName", "createdAt")

        self.tree = ttk.Treeview(table_frame, columns=columns, show="headings",height=10)

        self.tree.heading("id", text="ID")
        self.tree.heading("title", text="Tiêu đề")
        self.tree.heading("status", text="Trạng thái")
        self.tree.heading("categoryName", text="Chuyên mục")
        self.tree.heading("authorName", text="Tác giả")
        self.tree.heading("createdAt", text="Ngày tạo")

        self.tree.column("id", width=45, anchor="center")
        self.tree.column("title", width=250)
        self.tree.column("status", width=150)
        self.tree.column("categoryName", width=130)
        self.tree.column("authorName", width=130)
        self.tree.column("createdAt", width=150)

        # Nền sáng cố định nên chữ cũng cố định, để đọc được ở cả theme tối.
        self.tree.tag_configure("breaking", background="#ffe3e3", foreground="#b00020")

        scrollbar = ttk.Scrollbar(
            table_frame,
            orient="vertical",
            command=self.tree.yview
        )

        self.tree.configure(yscrollcommand=scrollbar.set)

        self.tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.tree.bind("<<TreeviewSelect>>", self.on_select)
        self.tree.bind("<Double-1>", self.open_detail)

        paging = ttk.Frame(self)
        paging.pack(fill="x", pady=(0, 8))
        self.prev_button = ttk.Button(
            paging, text="< Trước", command=lambda: self.go_to_page(self.page - 1))
        self.prev_button.pack(side="left", padx=5)
        self.page_var = tk.StringVar()
        ttk.Label(paging, textvariable=self.page_var).pack(side="left", padx=5)
        self.next_button = ttk.Button(
            paging, text="Sau >", command=lambda: self.go_to_page(self.page + 1))
        self.next_button.pack(side="left", padx=5)
        self.size_combo = ttk.Combobox(
            paging, state="readonly", width=5, values=("10", "20", "50", "100"))
        self.size_combo.set("20")
        self.size_combo.pack(side="right", padx=5)
        self.size_combo.bind("<<ComboboxSelected>>", lambda _event: self.go_to_page(0))
        ttk.Label(paging, text="Số dòng/trang:").pack(side="right")
        self._update_paging(0)

        form = ttk.LabelFrame(self, text="Thông tin bài viết", padding=10)
        form.pack(fill="x", pady=(0, 10))

        ttk.Label(form, text="Tiêu đề:").grid(
            row=0, column=0, sticky="w", padx=5, pady=5
        )

        self.title_entry = ttk.Entry(form)
        self.title_entry.grid(
            row=0, column=1, sticky="ew", padx=5, pady=5
        )

        ttk.Label(form, text="Chuyên mục:").grid(
            row=1, column=0, sticky="w", padx=5, pady=5
        )

        self.category_combo = ttk.Combobox(
            form, state="readonly"
        )
        self.category_combo.grid(
            row=1, column=1, sticky="ew", padx=5, pady=5
        )

        ttk.Label(form, text="Tác giả:").grid(
            row=0, column=2, sticky="w", padx=5, pady=5
        )

        self.author_combo = ttk.Combobox(
            form, state="readonly"
        )
        self.author_combo.grid(
            row=0, column=3, sticky="ew", padx=5, pady=5
        )

        ttk.Label(form, text="Nội dung:").grid(
            row=1, column=2, sticky="nw", padx=5, pady=5
        )

        self.content_text = tk.Text(form, width=40, height=5, wrap="word")
        self.content_text.grid(
            row=1, column=3, rowspan=3, sticky="nsew", padx=5, pady=5
        )

        ttk.Label(form, text="Hẹn giờ đăng:").grid(
            row=2, column=0, sticky="w", padx=5, pady=5
        )
        schedule = ttk.Frame(form)
        schedule.grid(row=2, column=1, sticky="ew", padx=5, pady=5)
        self.schedule_entry = ttk.Entry(schedule, width=17)
        self.schedule_entry.pack(side="left")
        self.schedule_button = ttk.Button(
            schedule, text="Đặt giờ", command=self.schedule)
        self.schedule_button.pack(side="left", padx=(6, 0))
        ttk.Label(form, text="(dd/mm/yyyy hh:mm)").grid(
            row=3, column=0, sticky="w", padx=5)

        self.breaking_var = tk.BooleanVar(value=False)
        ttk.Checkbutton(form, text="Tin nóng", variable=self.breaking_var).grid(
            row=3, column=1, sticky="w", padx=5, pady=5)

        self.editing_var = tk.StringVar()
        ttk.Label(form, textvariable=self.editing_var).grid(
            row=4, column=0, columnspan=4, sticky="w", padx=5)

        form.columnconfigure(1, weight=1)
        form.columnconfigure(3, weight=2)

        buttons = ttk.Frame(self)
        buttons.pack(fill="x")

        self.buttons = {}
        for name, text, command in (
            ("save", "Lưu nháp", self.save),
            ("publish", "Đăng", self.publish),
            ("archive", "Lưu trữ", self.archive),
            ("delete", "Xóa", self.delete),
            ("history", "Lịch sử", self.show_history),
            ("restore", "Khôi phục", self.restore),
            ("purge", "Xóa vĩnh viễn", self.purge),
            ("refresh", "Làm mới", self.refresh),
        ):
            self.buttons[name] = ttk.Button(buttons, text=text, command=command)
        self.buttons["schedule"] = self.schedule_button
        self._update_buttons()

        # Dành chỗ cho nút, form và phân trang trước; cửa sổ thấp thì bảng co lại.
        for widget in (buttons, form, paging) if self.can_edit else (buttons, paging):
            widget.pack_configure(side="bottom", before=table_frame)
        if not self.can_edit:
            form.pack_forget()

        self.reload()

    @property
    def selected_id(self):
        return self.article["id"] if self.article else None

    def _update_buttons(self):
        """Hiện đúng bộ nút cho danh sách/thùng rác và bật nút hợp với trạng thái bài."""
        article = self.article or {}
        status = article.get("status")
        trashed = bool(article.get("deletedAt"))
        in_trash = bool(self._filters.get("trash"))
        ready = not self._writing and self._opening_id is None

        if not self.can_edit:
            shown = ("refresh",)
        elif in_trash:
            shown = ("restore", "purge", "refresh") if self.can_purge else ("restore", "refresh")
        else:
            shown = ("save", "publish", "archive", "delete", "history", "refresh")
        for name, button in self.buttons.items():
            if name != "schedule":
                button.pack_forget()
        for name in shown:
            self.buttons[name].pack(side="left", padx=5)

        editable = not trashed and not in_trash
        enabled = {
            "refresh": True,
            "save": ready and editable,
            "publish": ready and editable and status != "PUBLISHED",
            "schedule": ready and editable and status in (None, "DRAFT"),
            "archive": ready and editable and status == "PUBLISHED",
            "delete": ready and bool(article) and editable,
            "history": ready and bool(article) and editable,
            "restore": ready and trashed,
            "purge": ready and trashed,
        }
        for name, value in enabled.items():
            self.buttons[name].state(["!disabled" if value else "disabled"])

        self.buttons["save"].configure(
            text="Lưu nháp" if status in (None, "DRAFT") else "Cập nhật")
        self.buttons["publish"].configure(
            text="Đăng lại" if status == "ARCHIVED" else "Đăng")
        if self._opening_id is not None:
            self.editing_var.set(f"Đang mở bài #{self._opening_id}...")
        elif article:
            self.editing_var.set(f"Đang sửa bài #{article['id']} - {describe_status(article)}")
        else:
            self.editing_var.set("Đang soạn bài mới")

    def reload(self):
        """Tải lại dữ liệu, giữ nguyên bài đang soạn, bộ lọc và trang hiện tại."""
        self.load_lookups()
        self._load(self.page)

    def load_lookups(self):
        self.tasks.run(
            lambda: (self.api.list("categories"), self.api.list("authors")),
            self._show_lookups,
            self._show_load_error)

    def _show_lookups(self, result):
        categories, authors = result
        # Nhớ lựa chọn theo ID vì nhãn thay đổi khi đổi tên.
        category_id = self.category_map.get(self.category_combo.get())
        author_id = self.author_map.get(self.author_combo.get())
        filter_category_id = self.category_map.get(self.filter_category_combo.get())
        filter_author_id = self.author_map.get(self.filter_author_combo.get())

        self.category_map = {
            f'{item["name"]} [{item["id"]}]': item["id"]
            for item in categories
        }
        self.author_map = {
            f'{item["name"]} [{item["id"]}]': item["id"]
            for item in authors
        }

        self.category_combo["values"] = list(self.category_map.keys())
        self.author_combo["values"] = list(self.author_map.keys())
        self.filter_category_combo["values"] = ["Tất cả"] + list(self.category_map.keys())
        self.filter_author_combo["values"] = ["Tất cả"] + list(self.author_map.keys())
        self._select_id(self.category_combo, self.category_map, category_id, "")
        self._select_id(self.author_combo, self.author_map, author_id, "")
        self._select_id(self.filter_category_combo, self.category_map,
                        filter_category_id, "Tất cả")
        self._select_id(self.filter_author_combo, self.author_map,
                        filter_author_id, "Tất cả")
        if self.on_categories:
            self.on_categories(self.category_map)

    def _show_load_error(self, exc):
        self.status_var.set(f"Lỗi tải dữ liệu: {exc}")

    @staticmethod
    def _select_id(combo, options, item_id, default):
        combo.set(next((name for name, value in options.items() if value == item_id),
                       default))

    def _update_paging(self, total):
        self.page_var.set(
            f"Trang {self.page + 1}/{max(self.total_pages, 1)} ({total} bài)")
        self.prev_button.state(["!disabled" if self.page > 0 else "disabled"])
        self.next_button.state(
            ["!disabled" if self.page + 1 < self.total_pages else "disabled"])

    def go_to_page(self, page):
        self._load(page)

    def refresh(self):
        """Làm mới theo yêu cầu người dùng: xóa form và áp dụng bộ lọc đang chọn."""
        self.clear_form()
        self._read_filters()
        self.load_lookups()
        self._load(self.page)

    def search(self):
        was_trash = bool(self._filters.get("trash"))
        self._read_filters()
        if was_trash != bool(self._filters.get("trash")) and self.article:
            # Bài đang mở không thuộc danh sách sắp hiện.
            self.clear_form()
        self._update_buttons()
        self._load(0)

    def _read_filters(self):
        # Chỉ đọc khi người dùng yêu cầu, để lần tự làm mới không dùng từ khóa đang gõ dở.
        self._filters = {
            "keyword": self.keyword_entry.get().strip() or None,
            "category_id": self.category_map.get(self.filter_category_combo.get()),
            "author_id": self.author_map.get(self.filter_author_combo.get()),
            **STATUS_FILTERS[self.filter_status_combo.get()],
        }

    def _load(self, page):
        query = dict(self._filters, size=int(self.size_combo.get()))

        def fetch():
            data = self.api.list_articles(page=page, **query)
            if data["items"] or page == 0:
                return page, data
            # Trang này không còn bài (vd. vừa xóa bài cuối): về trang cuối.
            last_page = max(data["totalPages"] - 1, 0)
            return last_page, self.api.list_articles(page=last_page, **query)

        self.tasks.run(fetch, self._show_articles, self._show_load_error)

    def _show_articles(self, result):
        page, data = result
        same_page = page == self.page
        self.page, self.total_pages = page, data["totalPages"]
        self._update_paging(data["totalElements"])
        self.status_var.set("" if data["items"] else "Không có bài viết.")

        open_id = self._opening_id or self.selected_id
        scroll = self.tree.yview()[0]
        self.tree.delete(*self.tree.get_children())
        for article in data["items"]:
            self.tree.insert(
                "", "end", iid=article["id"], values=(
                    article["id"],
                    display_title(article),
                    describe_status(article),
                    article["categoryName"],
                    article["authorName"],
                    format_datetime(article["createdAt"])
                ), tags=("breaking",) if article.get("breaking") else ()
            )
        if open_id is not None and self.tree.exists(str(open_id)):
            self.tree.selection_set(str(open_id))
        if same_page:
            self.tree.yview_moveto(scroll)

    def open_detail(self, event):
        # Bỏ qua double-click vào tiêu đề cột hoặc vùng trống.
        row = self.tree.identify_row(event.y)
        if not row:
            return
        self.tasks.run(
            lambda: self.api.get("articles", int(row)),
            lambda article: ArticleDetailWindow(self.winfo_toplevel(), article),
            self._show_error)

    @staticmethod
    def _show_error(exc):
        messagebox.showerror("Lỗi", str(exc))

    def on_select(self, event=None):
        selected = self.tree.selection()
        if not selected or not self.can_edit:
            return
        article_id = int(selected[0])
        # Bảng vừa tải lại và chọn lại đúng dòng cũ: không ghi đè nội dung đang sửa.
        if article_id in (self.selected_id, self._opening_id):
            return

        self._open(article_id)

    def _open(self, article_id):
        # Khóa các nút tới khi form có đúng nội dung của bài, để không lưu nhầm
        # nội dung bài cũ vào bài mới.
        self.article = None
        self._opening_id = article_id
        self._update_buttons()
        self.tasks.run(
            lambda: self.api.get("articles", article_id),
            lambda article: self._fill_form(article_id, article),
            lambda exc: self._open_failed(article_id, exc))

    def _open_failed(self, article_id, exc):
        if self._opening_id == article_id:
            self.clear_form()
        self._show_error(exc)

    def _fill_form(self, article_id, article):
        if self._opening_id != article_id:
            return  # người dùng đã chọn bài khác hoặc xóa form
        self._opening_id = None
        self.title_entry.delete(0, tk.END)
        self.title_entry.insert(0, article.get("title", ""))
        self.content_text.delete("1.0", tk.END)
        self.content_text.insert("1.0", article.get("content", ""))
        self._select_id(self.category_combo, self.category_map,
                        article.get("categoryId"), "")
        self._select_id(self.author_combo, self.author_map,
                        article.get("authorId"), "")
        self.breaking_var.set(bool(article.get("breaking")))
        self._adopt(article)

    def _adopt(self, article):
        """Nhận trạng thái và version mới của bài mà không đụng tới nội dung đang gõ."""
        self.article = article
        self.schedule_entry.delete(0, tk.END)
        self.schedule_entry.insert(0, format_datetime(article.get("publishAt")))
        self._update_buttons()

    def clear_form(self):
        self.article = None
        self._opening_id = None
        self.schedule_entry.delete(0, tk.END)
        self.breaking_var.set(False)
        self.title_entry.delete(0, tk.END)
        self.content_text.delete("1.0", tk.END)
        self.category_combo.set("")
        self.author_combo.set("")

        for item in self.tree.selection():
            self.tree.selection_remove(item)
        self._update_buttons()

    def get_form_data(self):
        title = self.title_entry.get().strip()
        content = self.content_text.get("1.0", tk.END).strip()

        category = self.category_combo.get()
        author = self.author_combo.get()

        if not title or not content:
            messagebox.showwarning(
                "Thông báo",
                "Vui lòng nhập đầy đủ tiêu đề và nội dung!"
            )
            return None

        if category not in self.category_map:
            messagebox.showwarning(
                "Thông báo", "Vui lòng chọn chuyên mục!"
            )
            return None

        if author not in self.author_map:
            messagebox.showwarning(
                "Thông báo", "Vui lòng chọn tác giả!"
            )
            return None

        return {
            "title": title,
            "content": content,
            "categoryId": self.category_map[category],
            "authorId": self.author_map[author],
            "breaking": self.breaking_var.get()
        }
    
    def _write(self, work, message, on_done):
        """Khóa nút khi đang gửi để bấm hai lần không gửi hai lần.

        work nhận hàm saved(article): gọi khi một bước trung gian đã lưu xong, để nếu
        bước sau lỗi thì form vẫn giữ đúng version mới nhất.
        """
        latest = []
        article_id = self.selected_id
        self._writing = True
        self._update_buttons()

        def done(result):
            self._writing = False
            on_done(result)
            self._update_buttons()
            self._load(self.page)
            messagebox.showinfo("Thành công", message)

        def failed(exc):
            self._writing = False
            if latest and self._opening_id is None and self.selected_id == article_id:
                self._adopt(latest[-1])
            self._update_buttons()
            self._load(self.page)
            if getattr(exc, "status", None) == 409 and article_id is not None:
                if messagebox.askyesno(
                        "Không thực hiện được",
                        f"{exc}\n\nTải bản mới nhất của bài này? "
                        "Nội dung đang sửa trong form sẽ bị thay thế."):
                    self._open(article_id)
            else:
                self._show_error(exc)

        self.tasks.run(lambda: work(latest.append), done, failed)

    def _keep_editing(self, article_id):
        """Sau khi lưu thì tiếp tục sửa bài đó, trừ khi người dùng đã chuyển sang bài khác."""
        def on_done(result):
            if self._opening_id is None and self.selected_id == article_id:
                self._adopt(result)
        return on_done

    def _save_then(self, message, new_fields, action=None, **params):
        """Bài mới: tạo với new_fields. Bài cũ: lưu nội dung rồi thực hiện action."""
        data = self.get_form_data()
        if data is None:
            return
        article = self.article

        def work(saved):
            if article is None:
                return self.api.create("articles", {**data, **new_fields})
            result = self.api.update(
                "articles", article["id"], {**data, "version": article["version"]})
            if action is None:
                return result
            saved(result)
            return self.api.article_action(
                article["id"], action, version=result["version"], **params)

        self._write(work, message, self._keep_editing(self.selected_id))

    def save(self):
        self._save_then("Đã lưu bài viết!", {"status": "DRAFT"})

    def publish(self):
        self._save_then("Đăng bài viết thành công!", {"status": "PUBLISHED"}, "publish")

    def schedule(self):
        text = self.schedule_entry.get().strip()
        if not text and not (self.article and self.article.get("publishAt")):
            messagebox.showwarning("Thông báo", "Vui lòng nhập giờ đăng!")
            return
        try:
            publish_at = parse_datetime(text) if text else None
        except ValueError:
            messagebox.showwarning(
                "Thông báo", "Giờ đăng phải có dạng dd/mm/yyyy hh:mm, vd. 31/12/2026 08:30.")
            return
        self._save_then(
            f"Bài sẽ tự đăng lúc {text}." if text else "Đã hủy hẹn giờ.",
            {"status": "DRAFT", "publishAt": publish_at},
            "schedule",
            **({"publishAt": publish_at} if publish_at else {}))

    def archive(self):
        article = self.article
        self._write(
            lambda _saved: self.api.article_action(
                article["id"], "archive", version=article["version"]),
            "Đã chuyển bài viết vào lưu trữ!", self._keep_editing(article["id"]))

    def delete(self):
        article_id = self.selected_id
        if messagebox.askyesno("Xác nhận", "Chuyển bài viết này vào thùng rác?"):
            self._write(lambda _saved: self.api.delete("articles", article_id),
                        "Đã chuyển bài viết vào thùng rác!", self._close_article(article_id))

    def restore(self):
        article_id = self.selected_id
        self._write(lambda _saved: self.api.article_action(article_id, "restore"),
                    "Đã khôi phục bài viết dưới dạng nháp!", self._close_article(article_id))

    def purge(self):
        article_id = self.selected_id
        if messagebox.askyesno(
                "Xác nhận",
                "Xóa vĩnh viễn bài viết này và toàn bộ lịch sử? Không thể hoàn tác."):
            self._write(lambda _saved: self.api.purge_article(article_id),
                        "Đã xóa vĩnh viễn bài viết!", self._close_article(article_id))

    def _close_article(self, article_id):
        def on_done(_result):
            if self.selected_id == article_id:
                self.clear_form()
        return on_done

    def show_history(self):
        article = self.article
        self.tasks.run(
            lambda: self.api.article_revisions(article["id"]),
            lambda revisions: HistoryWindow(
                self.winfo_toplevel(), article, revisions,
                lambda revision_id: self._restore_revision(article, revision_id)),
            self._show_error)

    def _restore_revision(self, article, revision_id):
        article_id = article["id"]
        if self.selected_id != article_id or self._writing:
            messagebox.showwarning(
                "Thông báo", "Hãy mở lại bài viết này trước khi khôi phục.")
            return
        if not messagebox.askyesno(
                "Xác nhận", "Khôi phục phiên bản này? Nội dung đang sửa trong form "
                            "sẽ bị thay thế."):
            return

        def on_done(result):
            if self.selected_id == article_id:
                self._opening_id = article_id
                self._fill_form(article_id, result)

        # Dùng version lúc mở lịch sử: nếu bài đã đổi từ đó thì backend sẽ báo.
        self._write(
            lambda _saved: self.api.restore_revision(
                article_id, revision_id, article["version"]),
            "Đã khôi phục phiên bản cũ!", on_done)
