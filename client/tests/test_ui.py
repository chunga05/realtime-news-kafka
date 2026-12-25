import threading
import tkinter as tk
import unittest
from datetime import datetime
from unittest.mock import Mock, patch

from api import ApiError
from background import TaskRunner
from ui.article_tab import ArticleTab
from ui.live_ticker import LiveTicker

ARTICLE = {"id": 7, "title": "Tin", "content": "Nội dung",
           "categoryId": 1, "categoryName": "A",
           "authorId": 1, "authorName": "B", "createdAt": ""}


class ManualTasks:
    """Giữ các lệnh lại tới khi test gọi finish(), giống backend trả lời chậm."""

    def __init__(self):
        self.pending = []

    def run(self, *job):
        self.pending.append(job)

    def finish(self):
        while self.pending:
            work, on_success, on_error = self.pending.pop(0)
            try:
                result = work()
            except ApiError as exc:
                on_error(exc)
            else:
                on_success(result)


class TaskRunnerTests(unittest.TestCase):
    def test_results_arrive_in_order_on_the_pumping_thread(self):
        tasks, received, done = TaskRunner(), [], threading.Event()
        worker = []

        def failing():
            worker.append(threading.current_thread())
            raise ApiError("hỏng")

        tasks.run(failing, received.append, lambda exc: received.append(str(exc)))
        tasks.run(lambda: 2, received.append, received.append)
        tasks.run(done.set, lambda _r: None, received.append)
        self.assertTrue(done.wait(5))
        self.assertEqual(received, [])

        while len(received) < 2:
            tasks.pump()

        self.assertEqual(received, ["hỏng", 2])
        self.assertIsNot(worker[0], threading.current_thread())


class UiTests(unittest.TestCase):
    def setUp(self):
        try:
            self.root = tk.Tk()
        except tk.TclError as exc:
            self.skipTest(f"Không có màn hình: {exc}")
        self.root.withdraw()
        self.addCleanup(self.root.destroy)

    def test_ticker_shows_last_event_and_reconnect_count(self):
        ticker = LiveTicker(self.root, on_follow=Mock())
        ticker.set_status("RECONNECTING", 3)
        ticker.set_event({"eventType": "ARTICLE_CREATED", "articleId": 7},
                         datetime(2026, 1, 2, 9, 8, 7))

        self.assertEqual(ticker.reconnect_var.get(), "Reconnect: 3")
        self.assertEqual(ticker.last_event_var.get(), "Nhận cuối: 09:08:07")

    def test_double_click_opens_detail_only_on_a_row(self):
        tab, tasks, _api = self.article_tab()

        with patch("ui.article_tab.ArticleDetailWindow") as window:
            with patch.object(tab.tree, "identify_row", return_value=""):
                tab.open_detail(Mock(y=0))
            window.assert_not_called()

            with patch.object(tab.tree, "identify_row", return_value="7"):
                tab.open_detail(Mock(y=30))
            tasks.finish()
            window.assert_called_once()
            self.assertEqual(window.call_args.args[1]["id"], 7)

    def article_tab(self):
        api, tasks = Mock(), ManualTasks()
        api.list.return_value = [{"id": 1, "name": "A"}]
        api.list_articles.return_value = {
            "items": [ARTICLE, dict(ARTICLE, id=8)],
            "totalPages": 1, "totalElements": 2}
        api.get.side_effect = lambda _resource, item_id: dict(
            ARTICLE, id=item_id, title=f"Tin {item_id}")
        tab = ArticleTab(self.root, api, tasks)
        tasks.finish()
        return tab, tasks, api

    def select(self, tab, row):
        tab.tree.selection_set(row)
        self.root.update()

    def test_reload_keeps_draft_selection_and_applied_filter(self):
        tab, tasks, api = self.article_tab()
        self.select(tab, "7")
        tasks.finish()
        tab.title_entry.insert("end", " đang sửa")
        tab.keyword_entry.insert(0, "gõ dở")

        tab.reload()
        tasks.finish()
        self.root.update()
        tasks.finish()

        self.assertEqual(tab.title_entry.get(), "Tin 7 đang sửa")
        self.assertEqual(tab.selected_id, 7)
        self.assertEqual(tab.tree.selection(), ("7",))
        self.assertIsNone(api.list_articles.call_args.kwargs.get("keyword"))

    def test_cannot_update_before_selected_article_is_loaded(self):
        tab, tasks, api = self.article_tab()
        self.select(tab, "7")
        tasks.finish()
        self.select(tab, "8")

        with patch("ui.article_tab.messagebox"):
            tab.update()
        tasks.finish()

        api.update.assert_not_called()
        self.assertEqual((tab.selected_id, tab.title_entry.get()), (8, "Tin 8"))

    def test_write_buttons_are_locked_while_sending(self):
        tab, tasks, api = self.article_tab()
        self.select(tab, "7")
        tasks.finish()

        with patch("ui.article_tab.messagebox"):
            tab.write_buttons[0].invoke()
            tab.write_buttons[0].invoke()
            tasks.finish()

        api.create.assert_called_once()
        self.assertFalse(tab.write_buttons[0].instate(["disabled"]))

    def test_follow_category_survives_rename_and_resets_on_delete(self):
        follow = Mock()
        ticker = LiveTicker(self.root, on_follow=follow)
        ticker.set_categories({"A [1]": 1, "B [2]": 2})
        follow.assert_not_called()

        ticker.follow_combo.set("B [2]")
        ticker._follow()
        ticker.set_categories({"A [1]": 1, "Mới [2]": 2})
        self.assertEqual(ticker.follow_combo.get(), "Mới [2]")
        follow.assert_called_once_with(2)

        ticker.set_categories({"A [1]": 1})
        self.assertEqual(follow.call_args.args, (None,))


if __name__ == "__main__":
    unittest.main()
