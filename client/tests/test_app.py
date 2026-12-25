import tkinter as tk
import unittest
from unittest.mock import patch

import main
from api import ApiError


def session(role, username="lan", token="t1"):
    return {"token": token, "user": {"id": 1, "username": username, "role": role,
                                     "enabled": True, "createdAt": ""}}


class SessionTests(unittest.TestCase):
    """Chuyển giữa màn hình đăng nhập và màn hình chính, không gọi mạng."""

    def setUp(self):
        for target in ("api.NewsApi._request", "realtime.RealtimeClient.start"):
            patcher = patch(target, side_effect=ApiError("không có mạng")
                            if "_request" in target else None)
            patcher.start()
            self.addCleanup(patcher.stop)
        try:
            self.app = main.App()
        except tk.TclError as exc:
            self.skipTest(f"Không có màn hình: {exc}")
        self.app.withdraw()
        self.addCleanup(self.app._close)

    def tabs(self):
        notebook = self.app.view.notebook
        return [notebook.tab(tab, "text") for tab in notebook.tabs()]

    def test_tabs_depend_on_role(self):
        viewer = ["Event Monitor", "Dashboard", "Bài viết"]
        editor = viewer + ["Chuyên mục", "Tác giả"]
        for role, expected in (("VIEWER", viewer), ("EDITOR", editor),
                               ("ADMIN", editor + ["Tài khoản", "Nhật ký"])):
            with self.subTest(role):
                self.app._on_login(session(role))
                self.assertEqual(self.tabs(), expected)
                self.app.logout()
                self.assertIsNone(self.app.view)

    def test_same_user_keeps_draft_after_session_expires(self):
        self.app._on_login(session("EDITOR"))
        view = self.app.view
        view.articles.title_entry.insert(0, "đang soạn")
        view._on_realtime_status("UNAUTHORIZED")
        view._expire()
        self.assertIsNotNone(self.app.login_view)
        self.assertFalse(view.winfo_manager())

        self.app._on_login(session("EDITOR", token="t2"))

        self.assertIs(self.app.view, view)
        self.assertEqual(view.articles.title_entry.get(), "đang soạn")
        self.assertEqual((view.api.token, view.realtime.token), ("t2", "t2"))

    def test_other_user_or_changed_role_does_not_see_previous_draft(self):
        self.app._on_login(session("EDITOR"))
        for other in (session("EDITOR", "minh"), session("VIEWER", "minh")):
            previous = self.app.view
            previous._expire()
            self.app._on_login(other)
            self.assertIsNot(self.app.view, previous)
            self.assertFalse(previous.winfo_exists())


if __name__ == "__main__":
    unittest.main()
