package com.example.news.controller;

import com.example.news.dto.ArticleRequest;
import com.example.news.dto.ArticleResponse;
import com.example.news.service.ArticleService;
import jakarta.validation.Valid;
import org.springframework.http.HttpStatus;
import org.springframework.web.bind.annotation.*;

import java.util.List;

@RestController
@RequestMapping("/api/articles")
public class ArticleController {

    private final ArticleService service;

    public ArticleController(ArticleService service) {
        this.service = service;
    }

    @GetMapping
    public List<ArticleResponse> list(@RequestParam(required = false) Long categoryId) {
        // TODO: gọi service
        throw new UnsupportedOperationException("TODO");
    }

    @GetMapping("/{id}")
    public ArticleResponse get(@PathVariable Long id) {
        // TODO
        throw new UnsupportedOperationException("TODO");
    }

    @PostMapping
    @ResponseStatus(HttpStatus.CREATED)
    public ArticleResponse create(@Valid @RequestBody ArticleRequest req) {
        // TODO
        throw new UnsupportedOperationException("TODO");
    }

    @PutMapping("/{id}")
    public ArticleResponse update(@PathVariable Long id, @Valid @RequestBody ArticleRequest req) {
        // TODO
        throw new UnsupportedOperationException("TODO");
    }

    @DeleteMapping("/{id}")
    @ResponseStatus(HttpStatus.NO_CONTENT)
    public void delete(@PathVariable Long id) {
        // TODO
    }
}
