import os

# Địa chỉ backend Spring Boot. Đổi bằng biến môi trường khi chạy từ máy khác:
#   set NEWS_API_URL=http://192.168.1.10:8080     (Windows)
#   export NEWS_API_URL=http://192.168.1.10:8080  (Linux/macOS)
SERVER_URL = os.environ.get("NEWS_API_URL", "http://localhost:8080")
API_URL = SERVER_URL + "/api"
STREAM_URL = API_URL + "/stream"
