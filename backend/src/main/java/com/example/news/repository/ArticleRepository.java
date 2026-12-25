package com.example.news.repository;

import com.example.news.model.Article;
import com.example.news.model.ArticleStatus;
import org.springframework.data.domain.Page;
import org.springframework.data.domain.Pageable;
import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.data.jpa.repository.Query;
import org.springframework.data.repository.query.Param;

import java.time.LocalDateTime;
import java.util.List;

public interface ArticleRepository extends JpaRepository<Article, Long> {

    long countByDeletedAtIsNull();

    long countByStatusAndDeletedAtIsNull(ArticleStatus status);

    List<Article> findTop5ByStatusAndDeletedAtIsNullOrderByPublishedAtDesc(ArticleStatus status);

    /** Tính cả bài trong thùng rác, vì chúng vẫn tham chiếu tới chuyên mục/tác giả. */
    long countByCategoryId(Long categoryId);

    long countByAuthorId(Long authorId);

    @Query("""
            select a.id from Article a
            where a.status = com.example.news.model.ArticleStatus.DRAFT
              and a.deletedAt is null
              and a.publishAt <= :now
            order by a.publishAt
            """)
    List<Long> findIdsDueForPublishing(@Param("now") LocalDateTime now);

    // cast: khi keyword là null, PostgreSQL không tự suy ra được kiểu chuỗi cho lower().
    @Query("""
            select a from Article a
            where (:keyword is null
                   or lower(a.title) like lower(concat('%', cast(:keyword as string), '%'))
                   or lower(a.content) like lower(concat('%', cast(:keyword as string), '%')))
              and (:categoryId is null or a.category.id = :categoryId)
              and (:authorId is null or a.author.id = :authorId)
              and (:status is null or a.status = :status)
              and ((:trash = true and a.deletedAt is not null)
                   or (:trash = false and a.deletedAt is null))
            """)
    Page<Article> search(
            @Param("keyword") String keyword,
            @Param("categoryId") Long categoryId,
            @Param("authorId") Long authorId,
            @Param("status") ArticleStatus status,
            @Param("trash") boolean trash,
            Pageable pageable);
}
