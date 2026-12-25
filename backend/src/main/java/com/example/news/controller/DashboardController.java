package com.example.news.controller;

import com.example.news.dto.ArticleResponse;
import com.example.news.dto.DashboardResponse;
import com.example.news.repository.ArticleRepository;
import com.example.news.repository.AuthorRepository;
import com.example.news.repository.CategoryRepository;
import org.springframework.data.domain.PageRequest;
import org.springframework.data.domain.Sort;
import org.springframework.transaction.annotation.Transactional;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

@RestController
@RequestMapping("/api/dashboard")
public class DashboardController {

    private final ArticleRepository articles;
    private final CategoryRepository categories;
    private final AuthorRepository authors;

    public DashboardController(ArticleRepository articles, CategoryRepository categories,
                               AuthorRepository authors) {
        this.articles = articles;
        this.categories = categories;
        this.authors = authors;
    }

    @GetMapping("/stats")
    @Transactional(readOnly = true)
    public DashboardResponse stats() {
        var latest = articles.findAll(
                        PageRequest.of(0, 5, Sort.by(Sort.Direction.DESC, "createdAt")))
                .map(ArticleResponse::from)
                .getContent();
        return new DashboardResponse(
                articles.count(),
                categories.count(),
                authors.count(),
                latest);
    }
}
