"""Cửa sổ lịch sử chỉnh sửa của một bài viết."""
import tkinter as tk
from tkinter import ttk

from articles import display_title, format_datetime


class HistoryWindow(tk.Toplevel):
    def __init__(self, parent, article, revisions, on_restore):
        """revisions: mới nhất trước. on_restore: hàm nhận id phiên bản cần khôi phục."""
        super().__init__(parent)
        self.title(f"Lịch sử bài viết #{article['id']}")
        self.geometry("820x480")
        self.revisions = {str(item["id"]): item for item in revisions}
        self.current_id = str(revisions[0]["id"]) if revisions else None
        self.on_restore = on_restore

        buttons = ttk.Frame(self, padding=8)
        buttons.pack(side="bottom", fill="x")
        self.restore_button = ttk.Button(
            buttons, text="Khôi phục phiên bản này", command=self._restore)
        self.restore_button.pack(side="left")
        ttk.Button(buttons, text="Đóng", command=self.destroy).pack(side="right")

        columns = ("time", "title")
        self.tree = ttk.Treeview(self, columns=columns, show="headings", selectmode="browse")
        self.tree.heading("time", text="Thời gian")
        self.tree.heading("title", text="Tiêu đề")
        self.tree.column("time", width=150, stretch=False)
        self.tree.column("title", width=230)
        self.tree.pack(side="left", fill="both", expand=True, padx=(8, 4), pady=(8, 0))

        self.preview = tk.Text(self, width=44, wrap="word", state="disabled")
        self.preview.pack(side="left", fill="both", expand=True, padx=(4, 8), pady=(8, 0))

        for item in revisions:
            time = format_datetime(item["createdAt"])
            if str(item["id"]) == self.current_id:
                time += " *"
            self.tree.insert("", "end", iid=str(item["id"]),
                             values=(time, display_title(item)))
        self.tree.bind("<<TreeviewSelect>>", lambda _event: self._show())
        if self.current_id:
            self.tree.selection_set(self.current_id)
        self._show()

    def _show(self):
        selection = self.tree.selection()
        # Dòng có dấu * là nội dung hiện tại nên không cần khôi phục.
        can_restore = bool(selection) and selection[0] != self.current_id
        self.restore_button.state(["!disabled" if can_restore else "disabled"])
        if not selection:
            return
        item = self.revisions[selection[0]]
        self.preview.configure(state="normal")
        self.preview.delete("1.0", tk.END)
        self.preview.insert(
            "1.0",
            f"{display_title(item)}\n{item['categoryName']} - {item['authorName']}\n\n"
            f"{item['content']}")
        self.preview.configure(state="disabled")

    def _restore(self):
        revision_id = int(self.tree.selection()[0])
        self.destroy()
        self.on_restore(revision_id)
