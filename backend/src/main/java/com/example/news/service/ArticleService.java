package com.example.news.service;

import com.example.news.dto.ArticleRequest;
import com.example.news.dto.ArticleResponse;
import com.example.news.kafka.NewsProducer;
import com.example.news.repository.ArticleRepository;
import com.example.news.repository.AuthorRepository;
import com.example.news.repository.CategoryRepository;
import org.springframework.stereotype.Service;

import java.util.List;

@Service
public class ArticleService {

    private final ArticleRepository articles;
    private final CategoryRepository categories;
    private final AuthorRepository authors;
    private final NewsProducer producer;

    public ArticleService(ArticleRepository articles, CategoryRepository categories,
                          AuthorRepository authors, NewsProducer producer) {
        this.articles = articles;
        this.categories = categories;
        this.authors = authors;
        this.producer = producer;
    }

    // TODO: thêm @Transactional(readOnly = true) cho các hàm đọc (vì quan hệ LAZY)
    public List<ArticleResponse> findAll(Long categoryId) {
        // TODO: categoryId == null -> lấy tất cả, ngược lại lọc theo chuyên mục
        throw new UnsupportedOperationException("TODO");
    }

    public ArticleResponse findById(Long id) {
        // TODO: không thấy -> ném NotFoundException
        throw new UnsupportedOperationException("TODO");
    }

    // TODO: @Transactional
    public ArticleResponse create(ArticleRequest req) {
        // TODO 1: tìm Category, Author theo id (không thấy -> NotFoundException)
        // TODO 2: lưu Article vào DB
        // TODO 3: producer.sendArticleCreated(ArticleEvent.created(...))
        throw new UnsupportedOperationException("TODO");
    }

    public ArticleResponse update(Long id, ArticleRequest req) {
        // TODO
        throw new UnsupportedOperationException("TODO");
    }

    public void delete(Long id) {
        // TODO
    }
}
