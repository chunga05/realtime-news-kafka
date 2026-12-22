package com.example.news.dto;

import com.example.news.model.Article;

import java.time.LocalDateTime;

/** Nội dung message gửi lên Kafka (sẽ được chuyển thành JSON). */
public record ArticleEvent(
        String type,
        Long id,
        String title,
        String summary,
        String category,
        String author,
        LocalDateTime createdAt) {

    public static ArticleEvent created(Article a) {
        if (a == null) {
            return new ArticleEvent("ARTICLE_CREATED", null, null, "", null, null, null);
        }

        String content = a.getContent();
        String summary = content == null ? "" : content.trim();
        if (summary.length() > 150) {
            summary = summary.substring(0, 150) + "...";
        }

        String category = a.getCategory() == null ? null : a.getCategory().getName();
        String author = a.getAuthor() == null ? null : a.getAuthor().getName();

        return new ArticleEvent(
                "ARTICLE_CREATED",
                a.getId(),
                a.getTitle(),
                summary,
                category,
                author,
                a.getCreatedAt());
    }
}
