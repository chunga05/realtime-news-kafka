import tkinter as tk
import unittest
from datetime import datetime
from unittest.mock import Mock, patch

from ui.article_tab import ArticleTab
from ui.live_ticker import LiveTicker

ARTICLE = {"id": 7, "title": "Tin", "content": "Nội dung",
           "categoryId": 1, "categoryName": "A",
           "authorId": 1, "authorName": "B", "createdAt": ""}


class UiTests(unittest.TestCase):
    def setUp(self):
        try:
            self.root = tk.Tk()
        except tk.TclError as exc:
            self.skipTest(f"Không có màn hình: {exc}")
        self.root.withdraw()
        self.addCleanup(self.root.destroy)

    def test_ticker_shows_last_event_and_reconnect_count(self):
        ticker = LiveTicker(self.root)
        ticker.set_status("RECONNECTING", 3)
        ticker.set_event({"eventType": "ARTICLE_CREATED", "articleId": 7},
                         datetime(2026, 1, 2, 9, 8, 7))

        self.assertEqual(ticker.reconnect_var.get(), "Reconnect: 3")
        self.assertEqual(ticker.last_event_var.get(), "Nhận cuối: 09:08:07")

    def test_double_click_opens_detail_only_on_a_row(self):
        api = Mock()
        api.list.return_value = []
        api.list_articles.return_value = {
            "items": [ARTICLE], "totalPages": 1, "totalElements": 1}
        api.get.return_value = ARTICLE
        tab = ArticleTab(self.root, api)

        with patch("ui.article_tab.ArticleDetailWindow") as window:
            with patch.object(tab.tree, "identify_row", return_value=""):
                tab.open_detail(Mock(y=0))
            window.assert_not_called()

            with patch.object(tab.tree, "identify_row", return_value="7"):
                tab.open_detail(Mock(y=30))
            window.assert_called_once_with(tab.winfo_toplevel(), ARTICLE)


if __name__ == "__main__":
    unittest.main()
