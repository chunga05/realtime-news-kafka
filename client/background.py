"""Chạy lệnh gọi API ở luồng nền để giao diện không bị treo khi backend chậm."""
import queue
import threading


class TaskRunner:
    """Một luồng duy nhất: các lệnh chạy lần lượt nên kết quả luôn về đúng thứ tự.

    Hàm work chạy ở luồng nền nên KHÔNG được chạm vào widget. on_success/on_error được
    gọi trong pump(), tức là ở luồng giao diện.
    """

    def __init__(self):
        self._jobs = queue.Queue()
        self._results = queue.Queue()
        threading.Thread(target=self._loop, daemon=True).start()

    def run(self, work, on_success, on_error):
        self._jobs.put((work, on_success, on_error))

    def stop(self):
        """Kết thúc luồng nền sau khi chạy xong các lệnh đang chờ."""
        self._jobs.put(None)

    def _loop(self):
        while (job := self._jobs.get()) is not None:
            work, on_success, on_error = job
            try:
                result = work()
            except Exception as exc:
                self._results.put((on_error, exc))
            else:
                self._results.put((on_success, result))

    def pump(self):
        while True:
            try:
                callback, value = self._results.get_nowait()
            except queue.Empty:
                return
            callback(value)
