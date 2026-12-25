package com.example.news.service;

import com.example.news.dto.ArticleEvent;
import com.example.news.dto.ArticleRequest;
import com.example.news.model.Article;
import com.example.news.model.Author;
import com.example.news.model.Category;
import com.example.news.repository.ArticleRepository;
import com.example.news.repository.AuthorRepository;
import com.example.news.repository.CategoryRepository;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;

import java.util.List;
import java.util.Optional;
import org.mockito.ArgumentCaptor;
import org.springframework.context.ApplicationEventPublisher;
import org.springframework.data.domain.PageImpl;
import org.springframework.data.domain.PageRequest;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertThrows;
import static org.mockito.Mockito.mock;
import static org.mockito.Mockito.verify;
import static org.mockito.Mockito.when;

class ArticleServiceTest {

    private ArticleRepository articles;
    private CategoryRepository categories;
    private AuthorRepository authors;
    private ApplicationEventPublisher events;
    private ArticleService service;

    @BeforeEach
    void setUp() {
        articles = mock(ArticleRepository.class);
        categories = mock(CategoryRepository.class);
        authors = mock(AuthorRepository.class);
        events = mock(ApplicationEventPublisher.class);
        service = new ArticleService(
                articles,
                categories,
                authors,
                events);
    }

    @Test
    void findAllUsesNewestArticlesWhenNoCategoryIsProvided() {
        Article article = article(1L);
        when(articles.findAllByOrderByCreatedAtDesc()).thenReturn(List.of(article));

        assertEquals(1, service.findAll(null).size());
        verify(articles).findAllByOrderByCreatedAtDesc();
    }

    @Test
    void findAllFiltersByCategoryRepositoryMethod() {
        Article article = article(2L);
        when(articles.findByCategoryIdOrderByCreatedAtDesc(7L)).thenReturn(List.of(article));

        assertEquals(1, service.findAll(7L).size());
        verify(articles).findByCategoryIdOrderByCreatedAtDesc(7L);
    }

    @Test
    void createSavesArticleAndReturnsResponse() {
        Category category = category();
        Author author = author();
        when(categories.findById(7L)).thenReturn(Optional.of(category));
        when(authors.findById(3L)).thenReturn(Optional.of(author));
        when(articles.save(org.mockito.ArgumentMatchers.any(Article.class))).thenAnswer(invocation -> {
            Article saved = invocation.getArgument(0);
            saved.setId(10L);
            return saved;
        });

        ArticleRequest request = new ArticleRequest("Bài mới", "Nội dung mới", 7L, 3L);
        assertEquals("Bài mới", service.create(request).title());
        assertEquals("ARTICLE_CREATED", publishedEvent().eventType());
    }

    @Test
    void updateChangesArticleFields() {
        Article existing = article(2L);
        when(articles.findById(2L)).thenReturn(Optional.of(existing));
        when(categories.findById(7L)).thenReturn(Optional.of(category()));
        when(authors.findById(3L)).thenReturn(Optional.of(author()));
        when(articles.saveAndFlush(existing)).thenReturn(existing);

        service.update(2L, new ArticleRequest("Tiêu đề mới", "Nội dung mới", 7L, 3L));

        assertEquals("Tiêu đề mới", existing.getTitle());
        assertEquals("Nội dung mới", existing.getContent());
        assertEquals("ARTICLE_UPDATED", publishedEvent().eventType());
    }

    @Test
    void deleteRemovesExistingArticle() {
        Article existing = article(2L);
        when(articles.findById(2L)).thenReturn(Optional.of(existing));

        service.delete(2L);

        verify(articles).delete(existing);
        assertEquals("ARTICLE_DELETED", publishedEvent().eventType());
    }

    @Test
    void searchReturnsPaginatedArticleResponses() {
        Article article = article(2L);
        when(articles.search("tin", 7L, 3L, PageRequest.of(0, 20)))
                .thenReturn(new PageImpl<>(List.of(article), PageRequest.of(0, 20), 1));

        com.example.news.dto.PageResponse<com.example.news.dto.ArticleResponse> result =
                service.search("tin", 7L, 3L, PageRequest.of(0, 20));

        assertEquals(1, result.items().size());
        assertEquals(1, result.totalElements());
    }

    @Test
    void findByIdThrowsNotFoundForMissingArticle() {
        when(articles.findById(404L)).thenReturn(Optional.empty());

        assertThrows(com.example.news.exception.NotFoundException.class,
                () -> service.findById(404L));
    }

    private ArticleEvent publishedEvent() {
        ArgumentCaptor<Object> captor = ArgumentCaptor.forClass(Object.class);
        verify(events).publishEvent(captor.capture());
        return (ArticleEvent) captor.getValue();
    }

    private Article article(Long id) {
        Category category = category();
        Author author = author();

        Article article = new Article();
        article.setId(id);
        article.setTitle("Tiêu đề");
        article.setContent("Nội dung");
        article.setCategory(category);
        article.setAuthor(author);
        return article;
    }

    private Category category() {
        Category category = new Category();
        category.setId(7L);
        category.setName("Công nghệ");
        return category;
    }

    private Author author() {
        Author author = new Author();
        author.setId(3L);
        author.setName("Trần Lan");
        return author;
    }
}
