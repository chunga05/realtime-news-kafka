package com.example.news.repository;

import com.example.news.model.ArticleRevision;
import org.springframework.data.jpa.repository.JpaRepository;

import java.util.List;
import java.util.Optional;

public interface ArticleRevisionRepository extends JpaRepository<ArticleRevision, Long> {

    List<ArticleRevision> findTop50ByArticleIdOrderByIdDesc(Long articleId);

    Optional<ArticleRevision> findByIdAndArticleId(Long id, Long articleId);
}
