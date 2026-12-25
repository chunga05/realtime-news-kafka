package com.example.news.controller;

import com.example.news.dto.ArticleRequest;
import com.example.news.dto.ArticleResponse;
import com.example.news.dto.PageResponse;
import com.example.news.service.ArticleService;
import jakarta.validation.Valid;
import org.springframework.http.HttpStatus;
import org.springframework.web.bind.annotation.*;

import org.springframework.data.domain.PageRequest;
import org.springframework.data.domain.Pageable;
import org.springframework.data.domain.Sort;

import java.util.Set;

@RestController
@RequestMapping("/api/articles")
public class ArticleController {

    private final ArticleService service;

    public ArticleController(ArticleService service) {
        this.service = service;
    }

    @GetMapping
    public PageResponse<ArticleResponse> list(
            @RequestParam(required = false) String keyword,
            @RequestParam(required = false) Long categoryId,
            @RequestParam(required = false) Long authorId,
            @RequestParam(defaultValue = "0") int page,
            @RequestParam(defaultValue = "20") int size,
            @RequestParam(defaultValue = "createdAt,desc") String sort) {
        if (page < 0 || size < 1 || size > 100) {
            throw new IllegalArgumentException("page phải >= 0 và size từ 1 đến 100");
        }

        String[] sortParts = sort.split(",", -1);
        if (sortParts.length > 2) {
            throw new IllegalArgumentException("sort không hợp lệ");
        }
        String property = sortParts[0];
        if (!Set.of("id", "title", "createdAt", "updatedAt").contains(property)) {
            throw new IllegalArgumentException("sort không hỗ trợ trường: " + property);
        }
        String directionValue = sortParts.length > 1 ? sortParts[1] : "asc";
        if (!Set.of("asc", "desc").contains(directionValue.toLowerCase())) {
            throw new IllegalArgumentException("sort direction phải là asc hoặc desc");
        }
        Sort sortSpec = Sort.by(Sort.Direction.fromString(directionValue), property);
        Pageable pageable = PageRequest.of(page, size, sortSpec);
        return service.search(keyword, categoryId, authorId, pageable);
    }

    @GetMapping("/{id}")
    public ArticleResponse get(@PathVariable Long id) {
        return service.findById(id);
    }

    @PostMapping
    @ResponseStatus(HttpStatus.CREATED)
    public ArticleResponse create(@Valid @RequestBody ArticleRequest req) {
        return service.create(req);
    }

    @PutMapping("/{id}")
    public ArticleResponse update(@PathVariable Long id, @Valid @RequestBody ArticleRequest req) {
        return service.update(id, req);
    }

    @DeleteMapping("/{id}")
    @ResponseStatus(HttpStatus.NO_CONTENT)
    public void delete(@PathVariable Long id) {
        service.delete(id);
    }
}
