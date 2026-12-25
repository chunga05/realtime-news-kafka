import unittest
from unittest.mock import Mock, patch

import requests

from realtime import RealtimeClient


class Response:
    def iter_lines(self, decode_unicode=True):
        return iter([
            "event: news",
            'data: {"eventId":"1","eventType":"ARTICLE_CREATED","articleId":10}',
            "",
        ])


class RealtimeClientTests(unittest.TestCase):
    def test_sse_parser_queues_news_with_event_type(self):
        client = RealtimeClient("http://localhost/api/stream")
        client._read_events(Response())

        kind, payload = client._queue.get_nowait()
        self.assertEqual(kind, "news")
        self.assertEqual(payload["eventType"], "ARTICLE_CREATED")

    def test_http_error_is_not_reported_as_connected(self):
        client = RealtimeClient("http://localhost/api/stream")
        response = requests.Response()
        response.status_code = 500
        response.raw = Mock()
        client._stop.wait = lambda _seconds: client._stop.set()

        with patch("realtime.requests.get", return_value=response):
            client._run()

        statuses = [data for _kind, data in client._queue.queue]
        self.assertEqual(
            statuses, [RealtimeClient.ERROR, RealtimeClient.RECONNECTING])

    def test_pump_delivers_news_to_listener(self):
        client = RealtimeClient("http://localhost/api/stream")
        received = []
        client.subscribe(received.append)
        client._queue.put(("news", {"eventType": "ARTICLE_UPDATED"}))

        client.pump()

        self.assertEqual(received, [{"eventType": "ARTICLE_UPDATED"}])
        self.assertIsNotNone(client.last_event_at)

    def test_pump_delivers_status_to_listener(self):
        client = RealtimeClient("http://localhost/api/stream")
        statuses = []
        client.subscribe(lambda _event: None, statuses.append)
        client._queue.put(("status", RealtimeClient.CONNECTED))

        client.pump()

        self.assertEqual(statuses[-1], RealtimeClient.CONNECTED)


if __name__ == "__main__":
    unittest.main()
