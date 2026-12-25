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

    public static ArticleEvent created(Article article) {
        return forArticle("ARTICLE_CREATED", article);
    }

    public static ArticleEvent updated(Article article) {
        return forArticle("ARTICLE_UPDATED", article);
    }

    public static ArticleEvent deleted(Article article) {
        return forArticle("ARTICLE_DELETED", article);
    }

    private static ArticleEvent forArticle(String eventType, Article article) {
        if (article == null) {
            return new ArticleEvent(UUID.randomUUID().toString(), eventType,
                    LocalDateTime.now(), null, null);
        }

        ArticleResponse response = ArticleResponse.from(article);
        return new ArticleEvent(
                UUID.randomUUID().toString(),
                eventType,
                LocalDateTime.now(),
                article.getId(),
                response);
    }
}
