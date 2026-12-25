"""Gọi REST API của backend Spring Boot."""
import requests

from config import API_URL


class ApiError(Exception):
    """Lỗi từ backend / không kết nối được. Message dùng để hiển thị cho người dùng.

    status là mã HTTP, None nếu không nhận được phản hồi.
    """

    def __init__(self, message, status=None):
        super().__init__(message)
        self.status = status


class NewsApi:
    def __init__(self, base_url: str = API_URL):
        self.base_url = base_url
        self._session = requests.Session()
        self.token = None
        self.session_expired = False

    def _request(self, method: str, path: str, **kwargs):
        url = f"{self.base_url}/{path.lstrip('/')}"

        token = self.token
        headers = {"Authorization": f"Bearer {token}"} if token else {}

        try:
            response = self._session.request(
                method,
                url,
                headers=headers,
                timeout=10,
                **kwargs
            )

            # Bỏ qua phản hồi trễ của token cũ khi người dùng đã đăng nhập lại.
            if response.status_code == 401 and token and token == self.token:
                self.session_expired = True

            if not response.ok:
                try:
                    body = response.json()
                    message = body.get("message", response.text)
                except (ValueError, AttributeError):
                    message = response.text

                if not message or message == response.text and (
                        isinstance(message, str) and '"timestamp"' in message):
                    message = f"Lỗi máy chủ nội bộ (HTTP {response.status_code})"

                if not message:
                    message = f"Lỗi HTTP {response.status_code}"

                raise ApiError(str(message), response.status_code)

            if response.status_code == 204 or not response.content:
                return None

            try:
                return response.json()
            except ValueError:
                raise ApiError("Backend trả về dữ liệu không hợp lệ")

        except requests.RequestException as e:
            raise ApiError(f"Không thể kết nối đến máy chủ: {e}") from e

    def set_token(self, token):
        self.token = token
        self.session_expired = False

    def login(self, username, password):
        return self._request("POST", "auth/login",
                             json={"username": username, "password": password})

    def change_password(self, current, new):
        return self._request("POST", "auth/password",
                             json={"currentPassword": current, "newPassword": new})

    def reset_password(self, user_id, password):
        return self._request("POST", f"users/{user_id}/password",
                             json={"password": password})

    def audit_logs(self, username=None, page=0, size=50):
        params = {"page": page, "size": size}
        if username:
            params["username"] = username
        return self._request("GET", "audit-logs", params=params)

    # resource: "articles" | "categories" | "authors"
    def list(self, resource: str, **params):
        return self._request(
            "GET",
            resource,
            params=params
        )

    def list_articles(self, keyword=None, category_id=None, author_id=None,
                      status=None, trash=False,
                      page=0, size=20, sort="createdAt,desc"):
        params = {
            "page": page,
            "size": size,
            "sort": sort,
        }
        if keyword:
            params["keyword"] = keyword
        if category_id is not None:
            params["categoryId"] = category_id
        if author_id is not None:
            params["authorId"] = author_id
        if status:
            params["status"] = status
        if trash:
            params["trash"] = "true"
        return self._request("GET", "articles", params=params)

    def article_action(self, article_id, action, **params):
        """action: publish | schedule | archive | restore."""
        return self._request("POST", f"articles/{article_id}/{action}", params=params)

    def purge_article(self, article_id):
        return self._request("DELETE", f"articles/{article_id}/permanent")

    def article_revisions(self, article_id):
        return self._request("GET", f"articles/{article_id}/revisions")

    def restore_revision(self, article_id, revision_id, version):
        return self._request(
            "POST", f"articles/{article_id}/revisions/{revision_id}/restore",
            params={"version": version})

    def dashboard_stats(self):
        return self._request("GET", "dashboard/stats")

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
