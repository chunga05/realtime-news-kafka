package com.example.news.dto;

import com.example.news.model.Article;
import com.example.news.model.ArticleStatus;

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
        LocalDateTime updatedAt,
        ArticleStatus status,
        boolean breaking,
        LocalDateTime publishAt,
        LocalDateTime publishedAt,
        LocalDateTime deletedAt,
        Long version) {

    public static ArticleResponse from(Article a) {
        return new ArticleResponse(
                a.getId(),
                a.getTitle(),
                a.getContent(),
                a.getCategory().getId(),
                a.getCategory().getName(),
                a.getAuthor().getId(),
                a.getAuthor().getName(),
                a.getCreatedAt(),
                a.getUpdatedAt(),
                a.getStatus(),
                a.isBreaking(),
                a.getPublishAt(),
                a.getPublishedAt(),
                a.getDeletedAt(),
                a.getVersion()
        );
    }
}
