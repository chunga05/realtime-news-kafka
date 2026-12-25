package com.example.news.service;

import com.example.news.PostgresTestConfig;
import com.example.news.controller.AuthorController;
import com.example.news.controller.CategoryController;
import com.example.news.dto.ArticleEvent;
import com.example.news.dto.ArticleRequest;
import com.example.news.dto.ArticleResponse;
import com.example.news.dto.RevisionResponse;
import com.example.news.exception.ConflictException;
import com.example.news.exception.NotFoundException;
import com.example.news.model.Article;
import com.example.news.model.ArticleStatus;
import com.example.news.model.Author;
import com.example.news.model.Category;
import com.example.news.repository.ArticleRepository;
import com.example.news.repository.AuthorRepository;
import com.example.news.repository.CategoryRepository;
import jakarta.persistence.EntityManager;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.autoconfigure.jdbc.AutoConfigureTestDatabase;
import org.springframework.boot.test.autoconfigure.orm.jpa.DataJpaTest;
import org.springframework.context.annotation.Import;
import org.springframework.data.domain.PageRequest;
import org.springframework.test.context.event.ApplicationEvents;
import org.springframework.test.context.event.RecordApplicationEvents;

import java.time.LocalDateTime;
import java.util.List;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertNotNull;
import static org.junit.jupiter.api.Assertions.assertNull;
import static org.junit.jupiter.api.Assertions.assertThrows;
import static org.junit.jupiter.api.Assertions.assertTrue;

@DataJpaTest
@AutoConfigureTestDatabase(replace = AutoConfigureTestDatabase.Replace.NONE)
@Import({PostgresTestConfig.class, ArticleService.class, AuditService.class,
        ScheduledPublisher.class,
        CategoryController.class, AuthorController.class})
@RecordApplicationEvents
class ArticleServiceTest {

    @Autowired
    private ArticleService service;
    @Autowired
    private ScheduledPublisher publisher;
    @Autowired
    private CategoryController categoryController;
    @Autowired
    private AuthorController authorController;
    @Autowired
    private ArticleRepository articles;
    @Autowired
    private CategoryRepository categories;
    @Autowired
    private AuthorRepository authors;
    @Autowired
    private EntityManager entityManager;
    @Autowired
    private ApplicationEvents recorded;

    private Category category;
    private Author author;

    @BeforeEach
    void setUp() {
        category = new Category();
        category.setName("Công nghệ");
        categories.save(category);
        author = new Author();
        author.setName("Trần Lan");
        authors.save(author);
    }

    @Test
    void newArticleIsDraftAndDoesNotExposeItsContent() {
        ArticleResponse draft = service.create(request("Bí mật", null, null, null));

        assertEquals(ArticleStatus.DRAFT, draft.status());
        assertEquals(List.of("ARTICLE_CHANGED"), eventTypes());
        assertNull(lastEvent().article());
        assertEquals(draft.id(), lastEvent().articleId());
    }

    @Test
    void fullLifecycleNotifiesReadersOnlyWhenPublished() {
        ArticleResponse article = draft("Tin");
        article = service.update(article.id(), edit("Tin sửa", article));
        article = service.publish(article.id(), article.version());
        assertEquals("Tin sửa", lastEvent().article().title());
        assertNotNull(article.publishedAt());
        article = service.update(article.id(), edit("Tin đính chính", article));
        article = service.archive(article.id(), article.version());
        service.delete(article.id());

        assertEquals(ArticleStatus.ARCHIVED, article.status());
        assertEquals(List.of("ARTICLE_CHANGED", "ARTICLE_CHANGED", "ARTICLE_PUBLISHED",
                "ARTICLE_UPDATED", "ARTICLE_ARCHIVED", "ARTICLE_CHANGED"), eventTypes());
    }

    @Test
    void createCanPublishImmediately() {
        ArticleResponse article =
                service.create(request("Nóng", ArticleStatus.PUBLISHED, null, null));

        assertEquals(ArticleStatus.PUBLISHED, article.status());
        assertEquals(List.of("ARTICLE_PUBLISHED"), eventTypes());
    }

    @Test
    void invalidTransitionsAreRejected() {
        ArticleResponse article = draft("Tin");
        assertThrows(ConflictException.class,
                () -> service.archive(article.id(), article.version()));

        ArticleResponse published = service.publish(article.id(), article.version());
        assertThrows(ConflictException.class,
                () -> service.publish(published.id(), published.version()));
        assertThrows(ConflictException.class, () -> service.schedule(
                published.id(), published.version(), LocalDateTime.now().plusHours(1)));
        assertThrows(IllegalArgumentException.class,
                () -> service.create(request("x", ArticleStatus.ARCHIVED, null, null)));
    }

    @Test
    void scheduledArticleIsPublishedOnlyWhenDue() {
        LocalDateTime future = LocalDateTime.now().plusHours(1);
        ArticleResponse due = service.create(request("Tới giờ", null, future, null));
        ArticleResponse later = service.create(request("Chưa tới", null, future, null));
        ArticleResponse trashed = service.create(request("Đã xóa", null, future, null));
        service.delete(trashed.id());
        Article entity = articles.findById(due.id()).orElseThrow();
        entity.setPublishAt(LocalDateTime.now().minusSeconds(1));
        articles.saveAndFlush(entity);

        publisher.publishDueArticles();
        publisher.publishDueArticles();

        assertEquals(ArticleStatus.PUBLISHED, service.findById(due.id()).status());
        assertNull(service.findById(due.id()).publishAt());
        assertEquals(ArticleStatus.DRAFT, service.findById(later.id()).status());
        assertEquals(ArticleStatus.DRAFT, service.findById(trashed.id()).status());
        assertEquals(1, eventTypes().stream().filter("ARTICLE_PUBLISHED"::equals).count());
    }

    @Test
    void scheduleRejectsPastAndCanBeCancelled() {
        ArticleResponse article = draft("Tin");
        assertThrows(IllegalArgumentException.class, () -> service.schedule(
                article.id(), article.version(), LocalDateTime.now().minusMinutes(1)));

        ArticleResponse scheduled = service.schedule(
                article.id(), article.version(), LocalDateTime.now().plusHours(1));
        assertNotNull(scheduled.publishAt());
        assertNull(service.schedule(scheduled.id(), scheduled.version(), null).publishAt());
    }

    @Test
    void staleVersionCannotOverwriteNewerEdit() {
        ArticleResponse opened = draft("Gốc");
        service.update(opened.id(), edit("Người thứ nhất", opened));

        assertThrows(ConflictException.class,
                () -> service.update(opened.id(), edit("Người thứ hai", opened)));
        assertThrows(ConflictException.class,
                () -> service.publish(opened.id(), opened.version()));
        assertThrows(IllegalArgumentException.class,
                () -> service.update(opened.id(), request("x", null, null, null)));
        assertEquals("Người thứ nhất", service.findById(opened.id()).title());
    }

    @Test
    void trashHidesArticleAndRestoreReturnsItAsDraft() {
        ArticleResponse article =
                service.create(request("Tin", ArticleStatus.PUBLISHED, null, null));
        service.delete(article.id());

        assertEquals("ARTICLE_DELETED", lastEvent().eventType());
        assertEquals(List.of(), ids(false));
        assertEquals(List.of(article.id()), ids(true));
        assertThrows(ConflictException.class, () -> service.delete(article.id()));

        ArticleResponse restored = service.restore(article.id());
        assertEquals(ArticleStatus.DRAFT, restored.status());
        assertEquals(List.of(article.id()), ids(false));
        assertThrows(ConflictException.class, () -> service.restore(article.id()));
    }

    @Test
    void purgeOnlyRemovesTrashedArticleWithItsHistory() {
        ArticleResponse article = draft("Tin");
        assertThrows(ConflictException.class, () -> service.purge(article.id()));

        service.delete(article.id());
        service.purge(article.id());
        entityManager.flush();
        entityManager.clear();

        assertThrows(NotFoundException.class, () -> service.findById(article.id()));
        assertThrows(NotFoundException.class, () -> service.revisions(article.id()));
    }

    @Test
    void historyKeepsEveryVersionAndCanBeRestored() {
        ArticleResponse article = draft("Bản 1");
        article = service.update(article.id(), edit("Bản 2", article));
        ArticleResponse unchanged = service.update(article.id(), edit("Bản 2", article));
        assertEquals(article.version(), unchanged.version());

        List<RevisionResponse> history = service.revisions(article.id());
        assertEquals(List.of("Bản 2", "Bản 1"),
                history.stream().map(RevisionResponse::title).toList());

        ArticleResponse restored = service.restoreRevision(
                article.id(), history.get(1).id(), article.version());
        assertEquals("Bản 1", restored.title());
        assertEquals(3, service.revisions(article.id()).size());

        ArticleResponse other = draft("Bài khác");
        assertThrows(NotFoundException.class, () -> service.restoreRevision(
                other.id(), history.get(1).id(), other.version()));
    }

    @Test
    void categoryAndAuthorInUseCannotBeDeletedWithClearMessage() {
        ArticleResponse article = draft("Tin");
        service.delete(article.id());

        ConflictException ex = assertThrows(ConflictException.class,
                () -> categoryController.delete(category.getId()));
        assertTrue(ex.getMessage().contains("\"Công nghệ\" vì còn 1 bài viết"));
        assertThrows(ConflictException.class, () -> authorController.delete(author.getId()));

        service.purge(article.id());
        categoryController.delete(category.getId());
        assertFalse(categories.existsById(category.getId()));
    }

    @Test
    void searchFiltersByStatus() {
        draft("Nháp");
        ArticleResponse published =
                service.create(request("Đăng", ArticleStatus.PUBLISHED, null, null));

        var page = service.search(null, category.getId(), null, ArticleStatus.PUBLISHED, false,
                PageRequest.of(0, 20));

        assertEquals(List.of(published.id()),
                page.items().stream().map(ArticleResponse::id).toList());
        assertEquals(1, page.totalElements());
    }

    @Test
    void missingArticleIsReported() {
        assertThrows(NotFoundException.class, () -> service.findById(-1L));
    }

    private ArticleResponse draft(String title) {
        return service.create(request(title, null, null, null));
    }

    private ArticleRequest edit(String title, ArticleResponse current) {
        return request(title, null, null, current.version());
    }

    private ArticleRequest request(String title, ArticleStatus status,
                                   LocalDateTime publishAt, Long version) {
        return new ArticleRequest(title, "Nội dung", category.getId(), author.getId(),
                false, status, publishAt, version);
    }

    private List<Long> ids(boolean trash) {
        return service.search(null, category.getId(), null, null, trash, PageRequest.of(0, 20))
                .items().stream().map(ArticleResponse::id).toList();
    }

    private List<String> eventTypes() {
        return recorded.stream(ArticleEvent.class).map(ArticleEvent::eventType).toList();
    }

    private ArticleEvent lastEvent() {
        return recorded.stream(ArticleEvent.class).reduce((a, b) -> b).orElseThrow();
    }
}
