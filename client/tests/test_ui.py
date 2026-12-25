import threading
import tkinter as tk
import unittest
from datetime import datetime
from unittest.mock import Mock, patch

from api import ApiError
from background import TaskRunner
from ui.article_tab import ArticleTab
from ui.history_window import HistoryWindow
from ui.live_ticker import LiveTicker
from ui.password_dialog import PasswordDialog
from ui.users_tab import UsersTab

ARTICLE = {"id": 7, "title": "Tin", "content": "Nội dung",
           "categoryId": 1, "categoryName": "A",
           "authorId": 1, "authorName": "B", "createdAt": "",
           "status": "DRAFT", "version": 5}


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
        ticker.set_received(datetime(2026, 1, 2, 9, 8, 7))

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

    def article_tab(self, role="ADMIN"):
        api, tasks = Mock(), ManualTasks()
        api.list.return_value = [{"id": 1, "name": "A"}]
        api.list_articles.return_value = {
            "items": [ARTICLE, dict(ARTICLE, id=8)],
            "totalPages": 1, "totalElements": 2}
        api.get.side_effect = lambda _resource, item_id: dict(
            ARTICLE, id=item_id, title=f"Tin {item_id}")
        tab = ArticleTab(self.root, api, tasks, role=role)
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

    def test_buttons_are_locked_until_selected_article_is_loaded(self):
        tab, tasks, api = self.article_tab()
        self.select(tab, "7")
        tasks.finish()
        self.select(tab, "8")

        tab.buttons["save"].invoke()
        tab.buttons["publish"].invoke()
        tasks.finish()

        api.update.assert_not_called()
        api.create.assert_not_called()
        self.assertEqual((tab.selected_id, tab.title_entry.get()), (8, "Tin 8"))

    def fill(self, tab, title="Bài mới"):
        tab.title_entry.insert(0, title)
        tab.content_text.insert("1.0", "x")
        tab.category_combo.current(0)
        tab.author_combo.current(0)

    @patch("ui.article_tab.messagebox")
    def test_double_click_on_publish_creates_one_article(self, _box):
        tab, tasks, api = self.article_tab()
        api.create.return_value = dict(ARTICLE, id=9, status="PUBLISHED")
        self.fill(tab)

        tab.buttons["publish"].invoke()
        tab.buttons["publish"].invoke()
        tasks.finish()

        api.create.assert_called_once()
        self.assertEqual(api.create.call_args.args[1]["status"], "PUBLISHED")
        self.assertEqual(tab.selected_id, 9)
        self.assertTrue(tab.buttons["publish"].instate(["disabled"]))
        self.assertFalse(tab.buttons["archive"].instate(["disabled"]))

    @patch("ui.article_tab.messagebox")
    def test_publish_saves_edits_first_and_keeps_new_version_on_failure(self, box):
        box.askyesno.return_value = False
        tab, tasks, api = self.article_tab()
        self.select(tab, "7")
        tasks.finish()
        tab.title_entry.insert("end", " sửa")
        api.update.return_value = dict(ARTICLE, version=6)
        api.article_action.side_effect = ApiError("bận", 409)

        tab.buttons["publish"].invoke()
        tasks.finish()

        self.assertEqual(api.update.call_args.args[2]["title"], "Tin 7 sửa")
        self.assertEqual(api.update.call_args.args[2]["version"], 5)
        api.article_action.assert_called_once_with(7, "publish", version=6)
        self.assertEqual(tab.article["version"], 6)
        self.assertEqual(tab.title_entry.get(), "Tin 7 sửa")

    @patch("ui.article_tab.messagebox")
    def test_conflict_offers_to_load_latest_version(self, box):
        box.askyesno.return_value = True
        tab, tasks, api = self.article_tab()
        self.select(tab, "7")
        tasks.finish()
        tab.title_entry.insert("end", " của tôi")
        api.update.side_effect = ApiError("đã đổi", 409)
        api.get.side_effect = lambda *_: dict(ARTICLE, title="Bản mới", version=6)

        tab.buttons["save"].invoke()
        tasks.finish()

        self.assertEqual(tab.title_entry.get(), "Bản mới")
        self.assertEqual(tab.article["version"], 6)

    @patch("ui.article_tab.messagebox")
    def test_schedule_validates_and_sends_iso_time(self, box):
        tab, tasks, api = self.article_tab()
        api.create.return_value = dict(ARTICLE, publishAt="2030-12-31T08:30:00")
        self.fill(tab)
        tab.schedule_entry.insert(0, "31-12-2030")
        tab.schedule_button.invoke()
        api.create.assert_not_called()
        box.showwarning.assert_called_once()

        tab.schedule_entry.delete(0, "end")
        tab.schedule_entry.insert(0, "31/12/2030 08:30")
        tab.schedule_button.invoke()
        tasks.finish()

        self.assertEqual(api.create.call_args.args[1]["publishAt"], "2030-12-31T08:30:00")
        self.assertIn("Hẹn 31/12/2030 08:30", tab.editing_var.get())

    def test_trash_view_shows_only_trash_actions(self):
        tab, tasks, api = self.article_tab()
        api.get.side_effect = lambda *_: dict(ARTICLE, deletedAt="2026-01-01T00:00:00")
        tab.filter_status_combo.set("Thùng rác")
        tab.search()
        tasks.finish()
        self.select(tab, "7")
        tasks.finish()

        self.assertTrue(api.list_articles.call_args.kwargs["trash"])
        shown = [n for n, b in tab.buttons.items() if n != "schedule" and b.winfo_manager()]
        self.assertEqual(shown, ["restore", "purge", "refresh"])
        self.assertFalse(tab.buttons["restore"].instate(["disabled"]))
        self.assertTrue(tab.schedule_button.instate(["disabled"]))

    def visible(self, tab):
        return [n for n, b in tab.buttons.items() if n != "schedule" and b.winfo_manager()]

    def test_viewer_has_no_form_or_write_buttons(self):
        tab, tasks, api = self.article_tab("VIEWER")
        self.select(tab, "7")
        tasks.finish()

        self.assertEqual(self.visible(tab), ["refresh"])
        self.assertFalse(tab.title_entry.winfo_ismapped())
        self.assertFalse(tab.filter_status_combo.winfo_manager())
        api.get.assert_not_called()

    def test_editor_cannot_purge(self):
        tab, tasks, _api = self.article_tab("EDITOR")
        tab.filter_status_combo.set("Thùng rác")
        tab.search()
        self.assertEqual(self.visible(tab), ["restore", "refresh"])

    @patch("ui.users_tab.messagebox")
    def test_users_tab_updates_selected_account(self, _box):
        api, tasks = Mock(), ManualTasks()
        api.list.return_value = [{"id": 3, "username": "lan", "role": "VIEWER",
                                  "enabled": True, "createdAt": ""}]
        tab = UsersTab(self.root, api, tasks)
        tasks.finish()
        self.assertTrue(tab.update_button.instate(["disabled"]))
        tab.tree.selection_set("3")
        self.root.update()
        self.assertTrue(tab.create_button.instate(["disabled"]))

        tab.role_combo.set("EDITOR")
        tab.enabled_var.set(False)
        tab.update_button.invoke()
        tasks.finish()

        api.update.assert_called_once_with("users", 3, {"role": "EDITOR", "enabled": False})
        self.assertEqual(tab.username_entry.get(), "")

    def test_password_dialog_requires_matching_passwords(self):
        submit = Mock()
        dialog = PasswordDialog(self.root, submit)
        for entry, value in zip(dialog.entries, ("cu", "moi-123456", "khac")):
            entry.insert(0, value)
        dialog.submit_button.invoke()
        submit.assert_not_called()

        dialog.entries[2].delete(0, "end")
        dialog.entries[2].insert(0, "moi-123456")
        dialog.submit_button.invoke()
        self.assertEqual(submit.call_args.args[:2], ("cu", "moi-123456"))

    def test_history_restores_only_older_revisions(self):
        restore = Mock()
        revisions = [
            {"id": i, "title": f"Bản {i}", "content": "x", "categoryName": "A",
             "authorName": "B", "breaking": False, "createdAt": "2026-01-01T00:00:00"}
            for i in (2, 1)]
        window = HistoryWindow(self.root, ARTICLE, revisions, restore)
        self.assertTrue(window.restore_button.instate(["disabled"]))

        window.tree.selection_set("1")
        window._show()
        self.assertIn("Bản 1", window.preview.get("1.0", "end"))
        window.restore_button.invoke()

        restore.assert_called_once_with(1)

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
