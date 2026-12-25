package com.example.news.controller;

import com.example.news.model.AuditAction;
import com.example.news.service.AuditService;
import org.springframework.transaction.annotation.Transactional;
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
    private final AuditService audit;

    public AuthorController(AuthorRepository repo, ArticleRepository articles,
                            AuditService audit) {
        this.repo = repo;
        this.articles = articles;
        this.audit = audit;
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
    @Transactional
    @ResponseStatus(HttpStatus.CREATED)
    public Author create(@Valid @RequestBody Author a) {
        a.setId(null);
        Author saved = repo.save(a);
        audit.record(AuditAction.AUTHOR_CREATED, "AUTHOR", saved.getId(), saved.getName());
        return saved;
    }

    @PutMapping("/{id}")
    @Transactional
    public Author update(@PathVariable Long id, @Valid @RequestBody Author a) {
        Author old = get(id);
        old.setName(a.getName());
        old.setEmail(a.getEmail());
        repo.saveAndFlush(old);
        audit.record(AuditAction.AUTHOR_UPDATED, "AUTHOR", id, old.getName());
        return old;
    }

    @DeleteMapping("/{id}")
    @Transactional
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
        audit.record(AuditAction.AUTHOR_DELETED, "AUTHOR", id, target.getName());
    }
}
