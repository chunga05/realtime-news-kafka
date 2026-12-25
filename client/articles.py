"""Quy ước hiển thị trạng thái và thời gian của bài viết."""
from datetime import datetime

STATUS_LABELS = {"DRAFT": "Nháp", "PUBLISHED": "Đã đăng", "ARCHIVED": "Lưu trữ"}

# Chỉ các event này là tin mới với người đọc; những event khác chỉ để đồng bộ danh sách.
# ARTICLE_CREATED là tên cũ, có thể còn trong các event được gửi bù.
NOTIFY_EVENTS = {"ARTICLE_PUBLISHED", "ARTICLE_CREATED"}

DATETIME_FORMAT = "%d/%m/%Y %H:%M"


def format_datetime(value):
    """Chuỗi ISO của backend -> dd/MM/yyyy HH:mm."""
    return datetime.fromisoformat(value).strftime(DATETIME_FORMAT) if value else ""


def parse_datetime(text):
    """dd/MM/yyyy HH:mm -> chuỗi ISO cho backend; ValueError nếu sai định dạng."""
    return datetime.strptime(text.strip(), DATETIME_FORMAT).isoformat()


def describe_status(article):
    if article.get("deletedAt"):
        return "Thùng rác"
    if article.get("status") == "DRAFT" and article.get("publishAt"):
        return f"Hẹn {format_datetime(article['publishAt'])}"
    return STATUS_LABELS.get(article.get("status"), "")


def display_title(article):
    title = article.get("title") or ""
    return f"[NÓNG] {title}" if article.get("breaking") else title
