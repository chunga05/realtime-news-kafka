"""Tab CRUD bài viết (chọn chuyên mục, tác giả bằng Combobox)."""
import tkinter as tk
from tkinter import messagebox, ttk

from api import ApiError
from ui.article_detail_window import ArticleDetailWindow


class ArticleTab(ttk.Frame):
    def __init__(self, parent, api):
        super().__init__(parent, padding=8)
        self.api = api
        self.selected_id = None
        self.category_map, self.author_map = {}, {}
        self.page, self.total_pages = 0, 0
        filters = ttk.Frame(self)
        filters.pack(fill="x", pady=(0, 8))
        ttk.Label(filters, text="Từ khóa:").pack(side="left")
        self.keyword_entry = ttk.Entry(filters, width=24)
        self.keyword_entry.pack(side="left", padx=(4, 12))
        ttk.Label(filters, text="Chuyên mục:").pack(side="left")
        self.filter_category_combo = ttk.Combobox(filters, state="readonly", width=18)
        self.filter_category_combo.pack(side="left", padx=(4, 12))
        ttk.Label(filters, text="Tác giả:").pack(side="left")
        self.filter_author_combo = ttk.Combobox(filters, state="readonly", width=18)
        self.filter_author_combo.pack(side="left", padx=(4, 12))
        ttk.Button(filters, text="Tìm", command=self.search).pack(side="left")

        table_frame = ttk.LabelFrame(self,text="Danh sách bài viết", padding=8)
        table_frame.pack(fill=tk.BOTH, expand=True, pady = (0,10))
        self.status_var = tk.StringVar(value="Đang tải...")
        ttk.Label(table_frame, textvariable=self.status_var).pack(anchor="w")

        columns = ("id", "title", "categoryName", "authorName", "createdAt")

        self.tree = ttk.Treeview(table_frame, columns=columns, show="headings",height=10)

        self.tree.heading("id", text="ID")
        self.tree.heading("title", text="Tiêu đề")
        self.tree.heading("categoryName", text="Chuyên mục")
        self.tree.heading("authorName", text="Tác giả")
        self.tree.heading("createdAt", text="Ngày đăng")

        self.tree.column("id", width=45, anchor="center")
        self.tree.column("title", width=250)
        self.tree.column("categoryName", width=130)
        self.tree.column("authorName", width=130)
        self.tree.column("createdAt", width=150)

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

        self.content_text = tk.Text(form, height=5, wrap="word")
        self.content_text.grid(
            row=1, column=3, sticky="ew", padx=5, pady=5
        )

        form.columnconfigure(1, weight=1)
        form.columnconfigure(3, weight=2)

        buttons = ttk.Frame(self)
        buttons.pack(fill="x")

        ttk.Button(
            buttons, text="Đăng bài", command=self.add
        ).pack(side="left", padx=5)

        ttk.Button(
            buttons, text="Cập nhật", command=self.update
        ).pack(side="left", padx=5)

        ttk.Button(
            buttons, text="Xóa", command=self.delete
        ).pack(side="left", padx=5)

        ttk.Button(
            buttons, text="Làm mới", command=self.refresh
        ).pack(side="left", padx=5)

        # Dành chỗ cho nút, form và phân trang trước; cửa sổ thấp thì bảng co lại.
        for widget in (buttons, form, paging):
            widget.pack_configure(side="bottom", before=table_frame)

        self.load_lookups()
        self.refresh()

    def reload_lookups(self):
        """Gọi khi chuyên mục/tác giả thay đổi ở tab khác; giữ nguyên bài đang soạn."""
        self.load_lookups()
        self.refresh(keep_form=True)

    def load_lookups(self):
        try:
            categories = self.api.list("categories")
            authors = self.api.list("authors")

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

        except ApiError as e:
            messagebox.showerror("Lỗi", str(e))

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
        self.refresh(keep_form=True, page=page)

    def refresh(self, keep_form=False, page=None):
        page = self.page if page is None else page
        self.status_var.set("Đang tải...")
        try:
            category = self.filter_category_combo.get()
            author = self.filter_author_combo.get()
            category_id = self.category_map.get(category)
            author_id = self.author_map.get(author)
            query = dict(
                keyword=self.keyword_entry.get().strip() or None,
                category_id=category_id,
                author_id=author_id,
                size=int(self.size_combo.get()))
            data = self.api.list_articles(page=page, **query)
            if not data["items"] and page > 0:
                # Trang hiện tại không còn bài (vd. vừa xóa bài cuối): về trang cuối.
                page = max(data["totalPages"] - 1, 0)
                data = self.api.list_articles(page=page, **query)
            articles = data["items"]
            self.page, self.total_pages = page, data["totalPages"]
            self._update_paging(data["totalElements"])
            self.status_var.set("Không có bài viết." if not articles else "")
            self.tree.delete(*self.tree.get_children())
            for article in articles:
                self.tree.insert(
                    "", "end", iid=article["id"], values=(
                        article["id"],
                        article["title"],
                        article["categoryName"],
                        article["authorName"],
                        article["createdAt"]
                    )
                )

            if not keep_form:
                self.clear_form()
        except ApiError as e:
            self.status_var.set("Lỗi tải dữ liệu.")
            messagebox.showerror("Lỗi", str(e))

    def search(self):
        self.refresh(page=0)

    def open_detail(self, event):
        # Bỏ qua double-click vào tiêu đề cột hoặc vùng trống.
        row = self.tree.identify_row(event.y)
        if not row:
            return
        try:
            article = self.api.get("articles", int(row))
        except ApiError as e:
            messagebox.showerror("Lỗi", str(e))
            return
        ArticleDetailWindow(self.winfo_toplevel(), article)

    def on_select(self, event=None):
        selected = self.tree.selection()

        if not selected:
            return

        item = self.tree.item(selected[0])
        values = item["values"]

        self.selected_id = int(values[0])

        try:
            article = self.api.get("articles", self.selected_id)

            self.title_entry.delete(0, tk.END)
            self.title_entry.insert(0, article.get("title", ""))

            self.content_text.delete("1.0", tk.END)
            self.content_text.insert("1.0", article.get("content", ""))

            category_id = article.get("categoryId")
            author_id = article.get("authorId")

            for name, item_id in self.category_map.items():
                if item_id == category_id:
                    self.category_combo.set(name)
                    break

            for name, item_id in self.author_map.items():
                if item_id == author_id:
                    self.author_combo.set(name)
                    break

        except ApiError as e:
            messagebox.showerror("Lỗi", str(e))

    
    def clear_form(self):
        self.selected_id = None
        self.title_entry.delete(0, tk.END)
        self.content_text.delete("1.0", tk.END)
        self.category_combo.set("")
        self.author_combo.set("")

        for item in self.tree.selection():
            self.tree.selection_remove(item)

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
            "authorId": self.author_map[author]
        }
    
    def add(self):
        data = self.get_form_data()

        if data is None:
            return

        try:
            self.api.create("articles", data)

            messagebox.showinfo(
                "Thành công", "Đăng bài viết thành công!"
            )

            self.refresh()

        except ApiError as e:
            messagebox.showerror("Lỗi", str(e))

    def update(self):
        if self.selected_id is None:
            messagebox.showwarning(
                "Thông báo", "Vui lòng chọn bài viết để cập nhật!"
            )
            return
        data = self.get_form_data()

        if data is None:
            return
        else:
            try:
                self.api.update("articles", self.selected_id, data)

                messagebox.showinfo(
                    "Thành công", "Cập nhật bài viết thành công!"
                )

                self.refresh(keep_form=True)

            except ApiError as e:
                messagebox.showerror("Lỗi", str(e))

    def delete(self):
        if self.selected_id is None:
            messagebox.showwarning(
                "Thông báo", "Vui lòng chọn bài viết để xóa!"
            )
            return

        result = messagebox.askyesno(
            "Xác nhận",
            "Bạn có chắc chắn muốn xóa bài viết này không?"
        )

        if not result:
            return

        try:
            self.api.delete("articles", self.selected_id)

            messagebox.showinfo(
                "Thành công", "Xóa bài viết thành công!"
            )

            self.refresh()

        except ApiError as e:
            messagebox.showerror("Lỗi", str(e))
