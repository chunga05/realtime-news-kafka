package com.example.news.repository;

import com.example.news.model.Article;
import org.springframework.data.domain.Page;
import org.springframework.data.domain.Pageable;
import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.data.jpa.repository.Query;
import org.springframework.data.repository.query.Param;

import java.util.List;

public interface ArticleRepository extends JpaRepository<Article, Long> {

    List<Article> findAllByOrderByCreatedAtDesc();

    List<Article> findByCategoryIdOrderByCreatedAtDesc(Long categoryId);

    // cast: khi keyword là null, PostgreSQL không tự suy ra được kiểu chuỗi cho lower().
    @Query("""
            select a from Article a
            where (:keyword is null
                   or lower(a.title) like lower(concat('%', cast(:keyword as string), '%'))
                   or lower(a.content) like lower(concat('%', cast(:keyword as string), '%')))
              and (:categoryId is null or a.category.id = :categoryId)
              and (:authorId is null or a.author.id = :authorId)
            """)
    Page<Article> search(
            @Param("keyword") String keyword,
            @Param("categoryId") Long categoryId,
            @Param("authorId") Long authorId,
            Pageable pageable);
}
