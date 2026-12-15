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
        // TODO: tạo event "ARTICLE_CREATED" từ bài viết (summary = vài chục ký tự đầu của nội dung)
        throw new UnsupportedOperationException("TODO");
    }
}
