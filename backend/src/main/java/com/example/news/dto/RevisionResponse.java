package com.example.news.dto;

import com.example.news.model.ArticleRevision;

import java.time.LocalDateTime;

public record RevisionResponse(
        Long id,
        String title,
        String content,
        String categoryName,
        String authorName,
        boolean breaking,
        LocalDateTime createdAt) {

    public static RevisionResponse from(ArticleRevision r) {
        return new RevisionResponse(r.getId(), r.getTitle(), r.getContent(),
                r.getCategoryName(), r.getAuthorName(), r.isBreaking(), r.getCreatedAt());
    }
}
