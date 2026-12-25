package com.example.news.service;

import com.example.news.dto.ArticleRequest;
import com.example.news.dto.ArticleResponse;
import com.example.news.dto.PageResponse;
import com.example.news.repository.ArticleRepository;
import com.example.news.repository.AuthorRepository;
import com.example.news.repository.CategoryRepository;
import org.springframework.context.ApplicationEventPublisher;
import org.springframework.stereotype.Service;
import com.example.news.exception.NotFoundException;
import com.example.news.model.Article;
import com.example.news.model.Author;
import com.example.news.model.Category;
import com.example.news.dto.ArticleEvent;
import org.springframework.transaction.annotation.Transactional;
import org.springframework.data.domain.Pageable;
import org.springframework.data.domain.Page;

import java.util.List;

@Service
public class ArticleService {

    private final ArticleRepository articles;
    private final CategoryRepository categories;
    private final AuthorRepository authors;
    /** Event được NewsProducer gửi lên Kafka sau khi transaction commit. */
    private final ApplicationEventPublisher events;

    public ArticleService(ArticleRepository articles, CategoryRepository categories,
                          AuthorRepository authors, ApplicationEventPublisher events) {
        this.articles = articles;
        this.categories = categories;
        this.authors = authors;
        this.events = events;
    }

    @Transactional(readOnly = true)
    public List<ArticleResponse> findAll(Long categoryId) {
        List<Article> result = categoryId == null
                ? articles.findAllByOrderByCreatedAtDesc()
                : articles.findByCategoryIdOrderByCreatedAtDesc(categoryId);
        return result.stream().map(ArticleResponse::from).toList();
    }

    @Transactional(readOnly = true)
    public PageResponse<ArticleResponse> search(String keyword, Long categoryId, Long authorId,
                                                Pageable pageable) {
        String normalizedKeyword = keyword == null || keyword.isBlank() ? null : keyword.trim();
        Page<ArticleResponse> responsePage = articles
                .search(normalizedKeyword, categoryId, authorId, pageable)
                .map(ArticleResponse::from);
        return PageResponse.from(responsePage);
    }

    @Transactional(readOnly = true)
    public ArticleResponse findById(Long id) {
        Article article = articles.findById(id).orElseThrow(() -> new NotFoundException("bài viết", id));

        return ArticleResponse.from(article);
    }

    @Transactional
    public ArticleResponse create(ArticleRequest req) {

        Category category = categories.findById(req.categoryId()).orElseThrow(() ->new NotFoundException("Chuyên mục", req.categoryId()));

        Author author = authors.findById(req.authorId()).orElseThrow(() ->new NotFoundException("Tác giả", req.authorId()));
        Article article = new Article();
        article.setTitle(req.title());
        article.setContent(req.content());
        article.setCategory(category);
        article.setAuthor(author);

        Article saved = articles.save(article);

        events.publishEvent(ArticleEvent.created(saved));

        return ArticleResponse.from(saved);
    }

    @Transactional
    public ArticleResponse update(Long id, ArticleRequest req) {
        Article article = articles.findById(id).orElseThrow(() -> new NotFoundException("Bài viết", id));

        Category category = categories.findById(req.categoryId()).orElseThrow(() -> new NotFoundException("Chuyên mục", req.categoryId()));

        Author author = authors.findById(req.authorId()).orElseThrow(() -> new NotFoundException("Tác giả", req.authorId()));

        article.setTitle(req.title());
        article.setContent(req.content());
        article.setCategory(category);
        article.setAuthor(author);

        // Flush để @PreUpdate gán updatedAt trước khi tạo event và response.
        Article updated = articles.saveAndFlush(article);
        events.publishEvent(ArticleEvent.updated(updated));

        return ArticleResponse.from(updated);
    }

    @Transactional
    public void delete(Long id) {
        Article article = articles.findById(id).orElseThrow(() -> new NotFoundException("Bài viết", id));

        events.publishEvent(ArticleEvent.deleted(article));
        articles.delete(article);
    }
}
