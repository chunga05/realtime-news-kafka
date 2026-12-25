package com.example.news.controller;

import com.example.news.exception.ConflictException;
import com.example.news.exception.NotFoundException;
import com.example.news.model.Author;
import com.example.news.repository.ArticleRepository;
import com.example.news.repository.AuthorRepository;
import jakarta.validation.Valid;
import org.springframework.http.HttpStatus;
import org.springframework.web.bind.annotation.*;

import java.util.List;

@RestController
@RequestMapping("/api/authors")
public class AuthorController {

    private final AuthorRepository repo;
    private final ArticleRepository articles;

    public AuthorController(AuthorRepository repo, ArticleRepository articles) {
        this.repo = repo;
        this.articles = articles;
    }

    @GetMapping
    public List<Author> list() {
        return repo.findAllByOrderByCreatedAtDesc();
    }

    @GetMapping("/{id}")
    public Author get(@PathVariable Long id) {
        return repo.findById(id).orElseThrow(() -> new NotFoundException("Tác giả", id));
    }

    @PostMapping
    @ResponseStatus(HttpStatus.CREATED)
    public Author create(@Valid @RequestBody Author a) {
        a.setId(null);
        return repo.save(a);
    }

    @PutMapping("/{id}")
    public Author update(@PathVariable Long id, @Valid @RequestBody Author a) {
        Author old = get(id);
        old.setName(a.getName());
        old.setEmail(a.getEmail());
        return repo.save(old);
    }

    @DeleteMapping("/{id}")
    @ResponseStatus(HttpStatus.NO_CONTENT)
    public void delete(@PathVariable Long id) {
        Author target = get(id);
        long used = articles.countByAuthorId(id);
        if (used > 0) {
            throw new ConflictException("Không thể xóa tác giả \"" + target.getName() + "\" vì còn "
                    + used + " bài viết (kể cả trong thùng rác). "
                    + "Hãy chuyển hoặc xóa vĩnh viễn các bài đó trước.");
        }
        repo.delete(target);
    }
}
