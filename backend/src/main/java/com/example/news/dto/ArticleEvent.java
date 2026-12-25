package com.example.news.dto;

import com.example.news.model.Article;

import java.time.LocalDateTime;
import java.util.UUID;

public record ArticleEvent(
        String eventId,
        String eventType,
        LocalDateTime occurredAt,
        Long articleId,
        ArticleResponse article) {

    /** Bài vừa được đăng: loại duy nhất client dùng để thông báo cho người đọc. */
    public static ArticleEvent published(Article article) {
        return of("ARTICLE_PUBLISHED", article.getId(), ArticleResponse.from(article));
    }

    public static ArticleEvent updated(Article article) {
        return of("ARTICLE_UPDATED", article.getId(), ArticleResponse.from(article));
    }

    public static ArticleEvent archived(Article article) {
        return of("ARTICLE_ARCHIVED", article.getId(), ArticleResponse.from(article));
    }

    public static ArticleEvent deleted(Article article) {
        return of("ARTICLE_DELETED", article.getId(), ArticleResponse.from(article));
    }

    /**
     * Bài chưa công khai có thay đổi. Không kèm nội dung để bản nháp không lộ ra
     * luồng thông báo; client chỉ dùng để làm mới danh sách.
     */
    public static ArticleEvent changed(Long articleId) {
        return of("ARTICLE_CHANGED", articleId, null);
    }

    private static ArticleEvent of(String eventType, Long articleId, ArticleResponse article) {
        return new ArticleEvent(UUID.randomUUID().toString(), eventType,
                LocalDateTime.now(), articleId, article);
    }
}
