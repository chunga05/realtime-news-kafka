import threading
import unittest
from unittest.mock import Mock, patch

import requests

from realtime import RealtimeClient


def news(event_id, title="Tin"):
    return ["id:" + event_id, "event:news",
            'data:{"eventId":"%s","eventType":"ARTICLE_CREATED",'
            '"articleId":10,"article":{"title":"%s"}}' % (event_id, title),
            ""]


class Response:
    def __init__(self, *lines):
        self.lines = lines

    def iter_lines(self):
        return iter([line.encode("utf-8") for line in self.lines])


def read(client, *lines, stop=None):
    client._read_events(Response(*lines), stop or threading.Event())
    items = []
    while not client._queue.empty():
        items.append(client._queue.get_nowait())
    return items


class RealtimeClientTests(unittest.TestCase):
    def test_sse_parser_queues_news_with_event_type(self):
        client = RealtimeClient("http://localhost/api/stream")
        [(kind, payload)] = read(client, *news("1", "Tin\u2028mới"))

        self.assertEqual(kind, "news")
        self.assertEqual(payload["eventType"], "ARTICLE_CREATED")
        self.assertEqual(payload["article"]["title"], "Tin\u2028mới")

    def test_duplicate_event_is_ignored(self):
        client = RealtimeClient("http://localhost/api/stream")

        items = read(client, *news("1"), *news("2"), *news("1"))

        self.assertEqual([p["eventId"] for _k, p in items], ["1", "2"])

    def test_cursor_advances_without_data_and_is_sent_on_reconnect(self):
        client = RealtimeClient("http://localhost/api/stream")
        client.category_id = 3
        self.assertEqual(read(client, ":connected", "id:abc", "", ":ping", ""), [])

        stop = threading.Event()
        stop.wait = lambda _seconds: stop.set()
        with patch("realtime.requests.get",
                   side_effect=requests.ConnectionError) as get:
            client._run(stop)

        self.assertEqual(get.call_args.kwargs["headers"], {"Last-Event-ID": "abc"})
        self.assertEqual(get.call_args.kwargs["params"], {"categoryId": 3})
        self.assertEqual(get.call_args.kwargs["timeout"][1], client.READ_TIMEOUT)

    def test_replaced_stream_neither_emits_nor_moves_cursor(self):
        client = RealtimeClient("http://localhost/api/stream")
        stop = threading.Event()
        stop.set()

        client._dispatch(stop, "news", "9", '{"eventId":"9","eventType":"X"}')
        client._emit(stop, "status", client.ERROR)

        self.assertTrue(client._queue.empty())
        self.assertIsNone(client._last_event_id)

    def test_http_error_is_not_reported_as_connected(self):
        client = RealtimeClient("http://localhost/api/stream")
        response = requests.Response()
        response.status_code = 500
        response.raw = Mock()
        stop = threading.Event()
        stop.wait = lambda _seconds: stop.set()

        with patch("realtime.requests.get", return_value=response):
            client._run(stop)

        statuses = [data for _kind, data in client._queue.queue]
        self.assertEqual(
            statuses, [RealtimeClient.ERROR, RealtimeClient.RECONNECTING])

    def test_unauthorized_stops_reconnecting(self):
        client = RealtimeClient("http://localhost/api/stream", token="abc")
        response = requests.Response()
        response.status_code = 401
        response.raw = Mock()

        with patch("realtime.requests.get", return_value=response) as get:
            client._run(threading.Event())

        get.assert_called_once()
        self.assertEqual(get.call_args.kwargs["headers"], {"Authorization": "Bearer abc"})
        self.assertEqual(client._queue.get_nowait(), ("status", client.UNAUTHORIZED))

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
