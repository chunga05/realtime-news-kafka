"""Gọi REST API của backend Spring Boot."""
import requests

from config import API_URL


class ApiError(Exception):
    """Lỗi từ backend / không kết nối được. Message dùng để hiển thị cho người dùng."""


class NewsApi:
    def __init__(self, base_url: str = API_URL):
        self.base_url = base_url
        self._session = requests.Session()

    def _request(self, method: str, path: str, **kwargs):
        # TODO: gọi self._session.request(...), bắt requests.RequestException,
        #       nếu HTTP lỗi thì ném ApiError(message lấy từ JSON {"message": ...})
        raise NotImplementedError

    # resource: "articles" | "categories" | "authors"
    def list(self, resource: str, **params):
        # TODO: GET /{resource}
        raise NotImplementedError

    def get(self, resource: str, item_id: int):
        # TODO: GET /{resource}/{id}
        raise NotImplementedError

    def create(self, resource: str, data: dict):
        # TODO: POST /{resource}
        raise NotImplementedError

    def update(self, resource: str, item_id: int, data: dict):
        # TODO: PUT /{resource}/{id}
        raise NotImplementedError

    def delete(self, resource: str, item_id: int):
        # TODO: DELETE /{resource}/{id}
        raise NotImplementedError
