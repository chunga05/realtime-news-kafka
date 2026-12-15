package com.example.news.controller;

import com.example.news.model.Category;
import com.example.news.repository.CategoryRepository;
import jakarta.validation.Valid;
import org.springframework.http.HttpStatus;
import org.springframework.web.bind.annotation.*;

import java.util.List;

@RestController
@RequestMapping("/api/categories")
public class CategoryController {

    private final CategoryRepository repo;

    public CategoryController(CategoryRepository repo) {
        this.repo = repo;
    }

    @GetMapping
    public List<Category> list() {
        // TODO
        throw new UnsupportedOperationException("TODO");
    }

    @GetMapping("/{id}")
    public Category get(@PathVariable Long id) {
        // TODO: không thấy -> NotFoundException
        throw new UnsupportedOperationException("TODO");
    }

    @PostMapping
    @ResponseStatus(HttpStatus.CREATED)
    public Category create(@Valid @RequestBody Category c) {
        // TODO
        throw new UnsupportedOperationException("TODO");
    }

    @PutMapping("/{id}")
    public Category update(@PathVariable Long id, @Valid @RequestBody Category c) {
        // TODO
        throw new UnsupportedOperationException("TODO");
    }

    @DeleteMapping("/{id}")
    @ResponseStatus(HttpStatus.NO_CONTENT)
    public void delete(@PathVariable Long id) {
        // TODO
    }
}
