"""Tab CRUD bài viết (chọn chuyên mục, tác giả bằng Combobox)."""
import tkinter as tk
from tkinter import messagebox, ttk

from api import ApiError


class ArticleTab(ttk.Frame):
    def __init__(self, parent, api):
        super().__init__(parent, padding=8)
        self.api = api
        self.selected_id = None
        self.category_map, self.author_map = {}, {}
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

        self.load_lookups()
        self.refresh()

        # TODO: bảng bài viết (Treeview), form: tiêu đề (Entry), chuyên mục + tác giả (Combobox),
        #       nội dung (Text), các nút Đăng bài / Cập nhật / Xoá / Làm mới
        # TODO: gọi self.load_lookups() rồi self.refresh()

    def load_lookups(self):
        try:
            categories = self.api.list("categories")
            authors = self.api.list("authors")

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
            self.filter_category_combo.set("Tất cả")
            self.filter_author_combo.set("Tất cả")

        except ApiError as e:
            messagebox.showerror("Lỗi", str(e))

    def refresh(self, keep_form=False):
        self.status_var.set("Đang tải...")
        try:
            category = self.filter_category_combo.get()
            author = self.filter_author_combo.get()
            category_id = self.category_map.get(category)
            author_id = self.author_map.get(author)
            data = self.api.list_articles(
                keyword=self.keyword_entry.get().strip() or None,
                category_id=category_id,
                author_id=author_id,
                page=0,
                size=100)
            articles = data["items"]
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
        self.refresh()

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
