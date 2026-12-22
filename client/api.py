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
        url = f"{self.base_url}/{path.lstrip('/')}"

        try:
            response = self._session.request(
                method,
                url,
                timeout=10,
                **kwargs
            )

            if not response.ok:
                try:
                    body = response.json()
                    message = body.get("message", response.text)
                except (ValueError, AttributeError):
                    message = response.text

                if not message:
                    message = f"Lỗi HTTP {response.status_code}"

                raise ApiError(str(message))

            if response.status_code == 204 or not response.content:
                return None

            try:
                return response.json()
            except ValueError:
                raise ApiError("Backend trả về dữ liệu không hợp lệ")

        except requests.RequestException as e:
            raise ApiError(f"Không thể kết nối đến máy chủ: {e}") from e

    # resource: "articles" | "categories" | "authors"
    def list(self, resource: str, **params):
        return self._request(
            "GET",
            resource,
            params=params
        )

    def get(self, resource: str, item_id: int):
        return self._request(
            "GET",
            f"{resource}/{item_id}"
        )

    def create(self, resource: str, data: dict):
        return self._request(
            "POST",
            resource,
            json=data
        )

    def update(self, resource: str, item_id: int, data: dict):
        return self._request(
            "PUT",
            f"{resource}/{item_id}",
            json=data
        )

    def delete(self, resource: str, item_id: int):
        return self._request(
            "DELETE",
            f"{resource}/{item_id}"
        )
