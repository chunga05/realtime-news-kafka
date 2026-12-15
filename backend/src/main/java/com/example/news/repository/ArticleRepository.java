package com.example.news.repository;

import com.example.news.model.Article;
import org.springframework.data.jpa.repository.JpaRepository;

import java.util.List;

public interface ArticleRepository extends JpaRepository<Article, Long> {

    List<Article> findAllByOrderByCreatedAtDesc();

    List<Article> findByCategoryIdOrderByCreatedAtDesc(Long categoryId);
}
