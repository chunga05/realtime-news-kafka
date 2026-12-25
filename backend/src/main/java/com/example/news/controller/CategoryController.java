package com.example.news.controller;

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

    public CategoryController(CategoryRepository repo, ArticleRepository articles) {
        this.repo = repo;
        this.articles = articles;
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
    @ResponseStatus(HttpStatus.CREATED)
    public Category create(@Valid @RequestBody Category c) {
        c.setId(null);
        return repo.save(c);
    }

    @PutMapping("/{id}")
    public Category update(@PathVariable Long id, @Valid @RequestBody Category c) {
        Category old = get(id);
        old.setName(c.getName());
        old.setDescription(c.getDescription());
        return repo.save(old);
    }

    @DeleteMapping("/{id}")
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
    }
}
