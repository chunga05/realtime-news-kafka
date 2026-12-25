package com.example.news.controller;

import com.example.news.model.AuditAction;
import com.example.news.service.AuditService;
import org.springframework.transaction.annotation.Transactional;
import com.example.news.exception.ConflictException;
import com.example.news.exception.NotFoundException;
import com.example.news.model.Category;
import com.example.news.repository.ArticleRepository;
import com.example.news.repository.CategoryRepository;
import jakarta.validation.Valid;
import org.springframework.http.HttpStatus;
import org.springframework.web.bind.annotation.*;

import java.util.List;

@RestController
@RequestMapping("/api/categories")
public class CategoryController {

    private final CategoryRepository repo;
    private final ArticleRepository articles;
    private final AuditService audit;

    public CategoryController(CategoryRepository repo, ArticleRepository articles,
                              AuditService audit) {
        this.repo = repo;
        this.articles = articles;
        this.audit = audit;
    }

    @GetMapping
    public List<Category> list() {
        return repo.findAllByOrderByCreatedAtDesc();
    }

    @GetMapping("/{id}")
    public Category get(@PathVariable Long id) {
        return repo.findById(id).orElseThrow(() -> new NotFoundException("Chuyên mục", id));
    }

    @PostMapping
    @Transactional
    @ResponseStatus(HttpStatus.CREATED)
    public Category create(@Valid @RequestBody Category c) {
        c.setId(null);
        Category saved = repo.save(c);
        audit.record(AuditAction.CATEGORY_CREATED, "CATEGORY", saved.getId(), saved.getName());
        return saved;
    }

    @PutMapping("/{id}")
    @Transactional
    public Category update(@PathVariable Long id, @Valid @RequestBody Category c) {
        Category old = get(id);
        old.setName(c.getName());
        old.setDescription(c.getDescription());
        repo.saveAndFlush(old);
        audit.record(AuditAction.CATEGORY_UPDATED, "CATEGORY", id, old.getName());
        return old;
    }

    @DeleteMapping("/{id}")
    @Transactional
    @ResponseStatus(HttpStatus.NO_CONTENT)
    public void delete(@PathVariable Long id) {
        Category target = get(id);
        long used = articles.countByCategoryId(id);
        if (used > 0) {
            throw new ConflictException("Không thể xóa chuyên mục \"" + target.getName() + "\" vì còn "
                    + used + " bài viết (kể cả trong thùng rác). "
                    + "Hãy chuyển hoặc xóa vĩnh viễn các bài đó trước.");
        }
        repo.delete(target);
        audit.record(AuditAction.CATEGORY_DELETED, "CATEGORY", id, target.getName());
    }
}
