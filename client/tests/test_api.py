import unittest
from unittest.mock import Mock

from api import ApiError, NewsApi


class Response:
    def __init__(self, status=200, payload=None, text=""):
        self.status_code = status
        self.ok = 200 <= status < 300
        self.content = b"x" if payload is not None or text else b""
        self._payload = payload
        self.text = text

    def json(self):
        if isinstance(self._payload, Exception):
            raise self._payload
        return self._payload


class NewsApiTests(unittest.TestCase):
    def test_list_articles_builds_pagination_filters(self):
        api = NewsApi("http://example.test")
        api._session = Mock()
        api._session.request.return_value = Response(payload={
            "items": [], "page": 2, "size": 10,
            "totalElements": 0, "totalPages": 0})

        result = api.list_articles(
            keyword="tin", category_id=3, author_id=4, page=2, size=10)

        params = api._session.request.call_args.kwargs["params"]
        self.assertEqual(params["keyword"], "tin")
        self.assertEqual(params["categoryId"], 3)
        self.assertEqual(params["authorId"], 4)
        self.assertEqual(params["page"], 2)
        self.assertEqual(result["page"], 2)

    def test_api_error_message(self):
        api = NewsApi("http://example.test")
        api._session = Mock()
        api._session.request.return_value = Response(
            status=400, payload={"message": "Yêu cầu không hợp lệ"})

        with self.assertRaisesRegex(ApiError, "Yêu cầu không hợp lệ"):
            api.list("articles")

    def test_token_is_sent_and_401_marks_session_expired(self):
        api = NewsApi("http://example.test")
        api._session = Mock()
        api._session.request.return_value = Response(
            status=401, payload={"message": "sai"})
        with self.assertRaises(ApiError):
            api.login("a", "b")
        self.assertFalse(api.session_expired)

        api.set_token("abc")
        with self.assertRaises(ApiError) as caught:
            api.list("articles")

        self.assertEqual(caught.exception.status, 401)
        self.assertTrue(api.session_expired)
        self.assertEqual(api._session.request.call_args.kwargs["headers"],
                         {"Authorization": "Bearer abc"})
        api.set_token("new")
        self.assertFalse(api.session_expired)

    def test_invalid_json_response(self):
        api = NewsApi("http://example.test")
        api._session = Mock()
        api._session.request.return_value = Response(payload=ValueError())

        with self.assertRaisesRegex(ApiError, "không hợp lệ"):
            api.dashboard_stats()


if __name__ == "__main__":
    unittest.main()
