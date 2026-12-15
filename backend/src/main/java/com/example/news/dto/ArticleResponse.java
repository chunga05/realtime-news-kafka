package com.example.news.dto;

import com.example.news.model.Article;

import java.time.LocalDateTime;

public record ArticleResponse(
        Long id,
        String title,
        String content,
        Long categoryId,
        String categoryName,
        Long authorId,
        String authorName,
        LocalDateTime createdAt,
        LocalDateTime updatedAt) {

    public static ArticleResponse from(Article a) {
        // TODO: chuyển Article (entity) thành ArticleResponse
        throw new UnsupportedOperationException("TODO");
    }
}
