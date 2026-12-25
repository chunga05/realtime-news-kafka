import os
import json
from pathlib import Path

# Địa chỉ backend Spring Boot. Đổi bằng biến môi trường khi chạy từ máy khác:
#   set NEWS_API_URL=http://192.168.1.10:8080     (Windows)
#   export NEWS_API_URL=http://192.168.1.10:8080  (Linux/macOS)
SERVER_URL = os.environ.get("NEWS_API_URL", "http://localhost:8080")
API_URL = SERVER_URL + "/api"
STREAM_URL = API_URL + "/stream"

THEME_CONFIG_PATH = Path(__file__).with_name("theme.json")


def load_theme():
    try:
        return json.loads(THEME_CONFIG_PATH.read_text(encoding="utf-8")).get("theme", "light")
    except (OSError, json.JSONDecodeError):
        return "light"


def save_theme(theme):
    THEME_CONFIG_PATH.write_text(
        json.dumps({"theme": theme}, ensure_ascii=False),
        encoding="utf-8")
