package com.example.news.service;

import com.example.news.model.AuditAction;
import com.example.news.dto.ArticleEvent;
import com.example.news.dto.ArticleRequest;
import com.example.news.dto.ArticleResponse;
import com.example.news.dto.PageResponse;
import com.example.news.dto.RevisionResponse;
import com.example.news.exception.ConflictException;
import com.example.news.exception.NotFoundException;
import com.example.news.model.Article;
import com.example.news.model.ArticleRevision;
import com.example.news.model.ArticleStatus;
import com.example.news.model.Author;
import com.example.news.model.Category;
import com.example.news.repository.ArticleRepository;
import com.example.news.repository.ArticleRevisionRepository;
import com.example.news.repository.AuthorRepository;
import com.example.news.repository.CategoryRepository;
import org.springframework.context.ApplicationEventPublisher;
import org.springframework.data.domain.Page;
import org.springframework.data.domain.Pageable;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.time.LocalDateTime;
import java.util.List;
import java.util.Objects;

/**
 * Quy trình biên tập: DRAFT -> PUBLISHED -> ARCHIVED (đăng lại được), thùng rác,
 * lịch sử chỉnh sửa. Mọi thao tác sửa đều kiểm tra version để không ghi đè lên nhau.
 */
@Service
public class ArticleService {

    public static final String EDITED_BY_OTHERS =
            "Bài viết đã được người khác thay đổi. Hãy tải bản mới nhất rồi thử lại.";

    private final ArticleRepository articles;
    private final ArticleRevisionRepository revisions;
    private final CategoryRepository categories;
    private final AuthorRepository authors;
    /** Event được NewsProducer gửi lên Kafka sau khi transaction commit. */
    private final ApplicationEventPublisher events;
    private final AuditService audit;

    public ArticleService(ArticleRepository articles, ArticleRevisionRepository revisions,
                          CategoryRepository categories, AuthorRepository authors,
                          ApplicationEventPublisher events, AuditService audit) {
        this.articles = articles;
        this.revisions = revisions;
        this.categories = categories;
        this.authors = authors;
        this.events = events;
        this.audit = audit;
    }

    @Transactional(readOnly = true)
    public PageResponse<ArticleResponse> search(String keyword, Long categoryId, Long authorId,
                                                ArticleStatus status, boolean trash,
                                                Pageable pageable) {
        String normalizedKeyword = keyword == null || keyword.isBlank() ? null : keyword.trim();
        Page<ArticleResponse> responsePage = articles
                .search(normalizedKeyword, categoryId, authorId, status, trash, pageable)
                .map(ArticleResponse::from);
        return PageResponse.from(responsePage);
    }

    /** Trả cả bài trong thùng rác (deletedAt khác null) để xem lại trước khi khôi phục. */
    @Transactional(readOnly = true)
    public ArticleResponse findById(Long id) {
        return ArticleResponse.from(find(id));
    }

    /** Dành cho người đọc: bài chưa đăng, đã lưu trữ hoặc đã xóa coi như không tồn tại. */
    @Transactional(readOnly = true)
    public ArticleResponse findPublished(Long id) {
        Article article = find(id);
        if (article.getStatus() != ArticleStatus.PUBLISHED || article.getDeletedAt() != null) {
            throw new NotFoundException("Bài viết", id);
        }
        return ArticleResponse.from(article);
    }

    @Transactional
    public ArticleResponse create(ArticleRequest req) {
        ArticleStatus status = req.status() == null ? ArticleStatus.DRAFT : req.status();
        if (status == ArticleStatus.ARCHIVED) {
            throw new IllegalArgumentException("Bài mới chỉ có thể là nháp hoặc đăng ngay.");
        }
        if (req.publishAt() != null) {
            if (status == ArticleStatus.PUBLISHED) {
                throw new IllegalArgumentException("Bài đăng ngay thì không hẹn giờ.");
            }
            requireFuture(req.publishAt());
        }

        Article article = new Article();
        applyContent(article, req.title(), req.content(), req.categoryId(), req.authorId(),
                req.breaking());
        article.setPublishAt(req.publishAt());
        if (status == ArticleStatus.PUBLISHED) {
            return publish(article, true);
        }
        articles.saveAndFlush(article);
        revisions.save(ArticleRevision.of(article));
        log(AuditAction.ARTICLE_CREATED, article);
        if (article.getPublishAt() != null) {
            log(AuditAction.ARTICLE_SCHEDULED, article);
        }
        events.publishEvent(ArticleEvent.changed(article.getId()));
        return ArticleResponse.from(article);
    }

    @Transactional
    public ArticleResponse update(Long id, ArticleRequest req) {
        Article article = findForEdit(id, req.version());
        return edit(article, req.title(), req.content(), req.categoryId(), req.authorId(),
                req.breaking(), AuditAction.ARTICLE_UPDATED);
    }

    /** Đăng bài nháp ngay, hoặc đăng lại bài đã lưu trữ. */
    @Transactional
    public ArticleResponse publish(Long id, Long version) {
        Article article = findForEdit(id, version);
        if (article.getStatus() == ArticleStatus.PUBLISHED) {
            throw new ConflictException("Bài viết đã được đăng.");
        }
        return publish(article, false);
    }

    /** publishAt null nghĩa là hủy hẹn giờ. */
    @Transactional
    public ArticleResponse schedule(Long id, Long version, LocalDateTime publishAt) {
        Article article = findForEdit(id, version);
        if (article.getStatus() != ArticleStatus.DRAFT) {
            throw new ConflictException("Chỉ hẹn giờ được cho bài nháp.");
        }
        if (publishAt != null) {
            requireFuture(publishAt);
        }
        article.setPublishAt(publishAt);
        articles.saveAndFlush(article);
        log(publishAt == null ? AuditAction.ARTICLE_UNSCHEDULED
                : AuditAction.ARTICLE_SCHEDULED, article);
        events.publishEvent(ArticleEvent.changed(id));
        return ArticleResponse.from(article);
    }

    /** Đăng một bài nếu đã tới giờ hẹn; kiểm tra lại vì bài có thể vừa bị sửa. */
    @Transactional
    public boolean publishIfDue(Long id) {
        Article article = articles.findById(id).orElse(null);
        if (article == null || article.getDeletedAt() != null
                || article.getStatus() != ArticleStatus.DRAFT
                || article.getPublishAt() == null
                || article.getPublishAt().isAfter(LocalDateTime.now())) {
            return false;
        }
        publish(article, false);
        return true;
    }

    @Transactional
    public ArticleResponse archive(Long id, Long version) {
        Article article = findForEdit(id, version);
        if (article.getStatus() != ArticleStatus.PUBLISHED) {
            throw new ConflictException("Chỉ lưu trữ được bài đã đăng.");
        }
        article.setStatus(ArticleStatus.ARCHIVED);
        articles.saveAndFlush(article);
        log(AuditAction.ARTICLE_ARCHIVED, article);
        events.publishEvent(ArticleEvent.archived(article));
        return ArticleResponse.from(article);
    }

    /** Chuyển vào thùng rác. */
    @Transactional
    public void delete(Long id) {
        Article article = find(id);
        requireNotInTrash(article);
        article.setDeletedAt(LocalDateTime.now());
        article.setPublishAt(null);
        articles.saveAndFlush(article);
        log(AuditAction.ARTICLE_TRASHED, article);
        events.publishEvent(article.getStatus() == ArticleStatus.PUBLISHED
                ? ArticleEvent.deleted(article)
                : ArticleEvent.changed(id));
    }

    /** Lấy khỏi thùng rác. Bài trở về nháp để không tự công khai lại ngoài ý muốn. */
    @Transactional
    public ArticleResponse restore(Long id) {
        Article article = findInTrash(id);
        article.setDeletedAt(null);
        article.setStatus(ArticleStatus.DRAFT);
        articles.saveAndFlush(article);
        log(AuditAction.ARTICLE_RESTORED, article);
        events.publishEvent(ArticleEvent.changed(id));
        return ArticleResponse.from(article);
    }

    /** Xóa hẳn một bài đang ở thùng rác, cùng lịch sử của nó. */
    @Transactional
    public void purge(Long id) {
        Article article = findInTrash(id);
        articles.delete(article);
        log(AuditAction.ARTICLE_PURGED, article);
        events.publishEvent(ArticleEvent.changed(id));
    }

    @Transactional(readOnly = true)
    public List<RevisionResponse> revisions(Long id) {
        find(id);
        return revisions.findTop50ByArticleIdOrderByIdDesc(id).stream()
                .map(RevisionResponse::from)
                .toList();
    }

    /** Đưa nội dung cũ trở lại dưới dạng một lần sửa mới; trạng thái bài giữ nguyên. */
    @Transactional
    public ArticleResponse restoreRevision(Long id, Long revisionId, Long version) {
        Article article = findForEdit(id, version);
        ArticleRevision revision = revisions.findByIdAndArticleId(revisionId, id)
                .orElseThrow(() -> new NotFoundException("Phiên bản", revisionId));
        return edit(article, revision.getTitle(), revision.getContent(),
                revision.getCategoryId(), revision.getAuthorId(), revision.isBreaking(),
                AuditAction.ARTICLE_REVISION_RESTORED);
    }

    private ArticleResponse edit(Article article, String title, String content,
                                 Long categoryId, Long authorId, boolean breaking,
                                 AuditAction action) {
        if (article.getTitle().equals(title) && article.getContent().equals(content)
                && article.getCategory().getId().equals(categoryId)
                && article.getAuthor().getId().equals(authorId)
                && article.isBreaking() == breaking) {
            return ArticleResponse.from(article);
        }
        applyContent(article, title, content, categoryId, authorId, breaking);
        // Flush để updatedAt và version mới có trong event và response.
        articles.saveAndFlush(article);
        revisions.save(ArticleRevision.of(article));
        log(action, article);
        events.publishEvent(article.getStatus() == ArticleStatus.PUBLISHED
                ? ArticleEvent.updated(article)
                : ArticleEvent.changed(article.getId()));
        return ArticleResponse.from(article);
    }

    private ArticleResponse publish(Article article, boolean isNew) {
        article.setStatus(ArticleStatus.PUBLISHED);
        article.setPublishedAt(LocalDateTime.now());
        article.setPublishAt(null);
        articles.saveAndFlush(article);
        if (isNew) {
            revisions.save(ArticleRevision.of(article));
            log(AuditAction.ARTICLE_CREATED, article);
        }
        log(AuditAction.ARTICLE_PUBLISHED, article);
        events.publishEvent(ArticleEvent.published(article));
        return ArticleResponse.from(article);
    }

    private void applyContent(Article article, String title, String content,
                              Long categoryId, Long authorId, boolean breaking) {
        Category category = categories.findById(categoryId)
                .orElseThrow(() -> new NotFoundException("Chuyên mục", categoryId));
        Author author = authors.findById(authorId)
                .orElseThrow(() -> new NotFoundException("Tác giả", authorId));
        article.setTitle(title);
        article.setContent(content);
        article.setCategory(category);
        article.setAuthor(author);
        article.setBreaking(breaking);
    }

    private void log(AuditAction action, Article article) {
        audit.record(action, "ARTICLE", article.getId(), article.getTitle());
    }

    private Article find(Long id) {
        return articles.findById(id).orElseThrow(() -> new NotFoundException("Bài viết", id));
    }

    private Article findForEdit(Long id, Long version) {
        if (version == null) {
            throw new IllegalArgumentException("Thiếu version của bài viết.");
        }
        Article article = find(id);
        requireNotInTrash(article);
        if (!Objects.equals(article.getVersion(), version)) {
            throw new ConflictException(EDITED_BY_OTHERS);
        }
        return article;
    }

    private Article findInTrash(Long id) {
        Article article = find(id);
        if (article.getDeletedAt() == null) {
            throw new ConflictException("Bài viết không nằm trong thùng rác.");
        }
        return article;
    }

    private void requireNotInTrash(Article article) {
        if (article.getDeletedAt() != null) {
            throw new ConflictException("Bài viết đang ở trong thùng rác.");
        }
    }

    private void requireFuture(LocalDateTime publishAt) {
        if (!publishAt.isAfter(LocalDateTime.now())) {
            throw new IllegalArgumentException("Giờ đăng phải ở tương lai.");
        }
    }
}
