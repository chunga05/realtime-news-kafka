package com.example.news.controller;

import com.example.news.model.Role;
import com.example.news.security.CurrentUser;
import java.time.Instant;
import com.example.news.model.Article;
import com.example.news.model.ArticleStatus;
import com.example.news.model.Author;
import com.example.news.model.Category;
import com.example.news.repository.ArticleRepository;
import com.example.news.repository.AuthorRepository;
import com.example.news.repository.CategoryRepository;
import org.junit.jupiter.api.Test;

import java.util.List;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.mockito.Mockito.mock;
import static org.mockito.Mockito.when;

class DashboardControllerTest {

    @Test
    void returnsRepositoryCountsAndLatestArticles() {
        ArticleRepository articles = mock(ArticleRepository.class);
        CategoryRepository categories = mock(CategoryRepository.class);
        AuthorRepository authors = mock(AuthorRepository.class);
        Category category = new Category();
        category.setId(1L);
        category.setName("Công nghệ");
        Author author = new Author();
        author.setId(2L);
        author.setName("Lan");
        Article article = new Article();
        article.setId(3L);
        article.setTitle("Tin mới");
        article.setContent("Nội dung");
        article.setCategory(category);
        article.setAuthor(author);

        when(articles.countByDeletedAtIsNull()).thenReturn(3L);
        when(categories.count()).thenReturn(2L);
        when(authors.count()).thenReturn(4L);
        when(articles.findTop5ByStatusAndDeletedAtIsNullOrderByPublishedAtDesc(
                ArticleStatus.PUBLISHED)).thenReturn(List.of(article));

        var result = new DashboardController(articles, categories, authors).stats(
                new CurrentUser(1L, "lan", Role.EDITOR, Instant.MAX));

        assertEquals(3L, result.articleCount());
        assertEquals(2L, result.categoryCount());
        assertEquals(4L, result.authorCount());
        assertEquals(1, result.latestArticles().size());
    }
}
