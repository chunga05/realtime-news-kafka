package com.example.news.controller;

import com.example.news.model.Author;
import com.example.news.repository.AuthorRepository;
import jakarta.validation.Valid;
import org.springframework.http.HttpStatus;
import org.springframework.web.bind.annotation.*;

import java.util.List;

@RestController
@RequestMapping("/api/authors")
public class AuthorController {

    private final AuthorRepository repo;

    public AuthorController(AuthorRepository repo) {
        this.repo = repo;
    }

    @GetMapping
    public List<Author> list() {
        // TODO
        throw new UnsupportedOperationException("TODO");
    }

    @GetMapping("/{id}")
    public Author get(@PathVariable Long id) {
        // TODO: không thấy -> NotFoundException
        throw new UnsupportedOperationException("TODO");
    }

    @PostMapping
    @ResponseStatus(HttpStatus.CREATED)
    public Author create(@Valid @RequestBody Author a) {
        // TODO
        throw new UnsupportedOperationException("TODO");
    }

    @PutMapping("/{id}")
    public Author update(@PathVariable Long id, @Valid @RequestBody Author a) {
        // TODO
        throw new UnsupportedOperationException("TODO");
    }

    @DeleteMapping("/{id}")
    @ResponseStatus(HttpStatus.NO_CONTENT)
    public void delete(@PathVariable Long id) {
        // TODO
    }
}
