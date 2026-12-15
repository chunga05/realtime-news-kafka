package com.example.news.model;

import jakarta.persistence.*;

import java.time.LocalDateTime;

@Entity
public class Article {

    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;

    @Column(nullable = false)
    private String title;

    @Column(nullable = false, length = 10000)
    private String content;

    @ManyToOne(optional = false, fetch = FetchType.LAZY)
    private Category category;

    @ManyToOne(optional = false, fetch = FetchType.LAZY)
    private Author author;

    private LocalDateTime createdAt;
    private LocalDateTime updatedAt;

    // TODO: @PrePersist -> gán createdAt, updatedAt
    // TODO: @PreUpdate  -> gán updatedAt
    // TODO: thêm getter/setter cho các trường
}
