package com.example.news.model;

import jakarta.persistence.Column;
import jakarta.persistence.Entity;
import jakarta.persistence.GeneratedValue;
import jakarta.persistence.GenerationType;
import jakarta.persistence.Id;

import java.time.LocalDateTime;

/** Bản chụp nội dung bài viết sau mỗi lần sửa. */
@Entity
public class ArticleRevision {

    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;

    @Column(nullable = false)
    private Long articleId;

    @Column(nullable = false)
    private String title;

    @Column(nullable = false, length = 10000)
    private String content;

    @Column(nullable = false)
    private Long categoryId;

    @Column(nullable = false)
    private String categoryName;

    @Column(nullable = false)
    private Long authorId;

    @Column(nullable = false)
    private String authorName;

    @Column(nullable = false)
    private boolean breaking;

    @Column(nullable = false)
    private LocalDateTime createdAt;

    protected ArticleRevision() {
    }

    public static ArticleRevision of(Article article) {
        ArticleRevision revision = new ArticleRevision();
        revision.articleId = article.getId();
        revision.title = article.getTitle();
        revision.content = article.getContent();
        revision.categoryId = article.getCategory().getId();
        revision.categoryName = article.getCategory().getName();
        revision.authorId = article.getAuthor().getId();
        revision.authorName = article.getAuthor().getName();
        revision.breaking = article.isBreaking();
        revision.createdAt = LocalDateTime.now();
        return revision;
    }

    public Long getId() {
        return id;
    }

    public Long getArticleId() {
        return articleId;
    }

    public String getTitle() {
        return title;
    }

    public String getContent() {
        return content;
    }

    public Long getCategoryId() {
        return categoryId;
    }

    public String getCategoryName() {
        return categoryName;
    }

    public Long getAuthorId() {
        return authorId;
    }

    public String getAuthorName() {
        return authorName;
    }

    public boolean isBreaking() {
        return breaking;
    }

    public LocalDateTime getCreatedAt() {
        return createdAt;
    }
}
