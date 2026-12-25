package com.example.news.controller;

import com.example.news.security.CurrentUser;
import org.springframework.security.core.annotation.AuthenticationPrincipal;
import com.example.news.dto.RevisionResponse;
import com.example.news.model.ArticleStatus;
import org.springframework.format.annotation.DateTimeFormat;
import java.time.LocalDateTime;
import java.util.List;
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
            @AuthenticationPrincipal CurrentUser user,
            @RequestParam(required = false) String keyword,
            @RequestParam(required = false) Long categoryId,
            @RequestParam(required = false) Long authorId,
            @RequestParam(required = false) ArticleStatus status,
            @RequestParam(defaultValue = "false") boolean trash,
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
        if (!user.canEdit()) {
            status = ArticleStatus.PUBLISHED;
            trash = false;
        }
        return service.search(keyword, categoryId, authorId, status, trash, pageable);
    }

    @GetMapping("/{id}")
    public ArticleResponse get(@PathVariable Long id, @AuthenticationPrincipal CurrentUser user) {
        return user.canEdit() ? service.findById(id) : service.findPublished(id);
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

    @PostMapping("/{id}/publish")
    public ArticleResponse publish(@PathVariable Long id, @RequestParam Long version) {
        return service.publish(id, version);
    }

    /** Không gửi publishAt nghĩa là hủy hẹn giờ. */
    @PostMapping("/{id}/schedule")
    public ArticleResponse schedule(
            @PathVariable Long id,
            @RequestParam Long version,
            @RequestParam(required = false)
            @DateTimeFormat(iso = DateTimeFormat.ISO.DATE_TIME) LocalDateTime publishAt) {
        return service.schedule(id, version, publishAt);
    }

    @PostMapping("/{id}/archive")
    public ArticleResponse archive(@PathVariable Long id, @RequestParam Long version) {
        return service.archive(id, version);
    }

    /** Chuyển vào thùng rác. */
    @DeleteMapping("/{id}")
    @ResponseStatus(HttpStatus.NO_CONTENT)
    public void delete(@PathVariable Long id) {
        service.delete(id);
    }

    @PostMapping("/{id}/restore")
    public ArticleResponse restore(@PathVariable Long id) {
        return service.restore(id);
    }

    /** Xóa hẳn; chỉ dùng được với bài trong thùng rác. */
    @DeleteMapping("/{id}/permanent")
    @ResponseStatus(HttpStatus.NO_CONTENT)
    public void purge(@PathVariable Long id) {
        service.purge(id);
    }

    @GetMapping("/{id}/revisions")
    public List<RevisionResponse> revisions(@PathVariable Long id) {
        return service.revisions(id);
    }

    @PostMapping("/{id}/revisions/{revisionId}/restore")
    public ArticleResponse restoreRevision(@PathVariable Long id, @PathVariable Long revisionId,
                                           @RequestParam Long version) {
        return service.restoreRevision(id, revisionId, version);
    }
}
