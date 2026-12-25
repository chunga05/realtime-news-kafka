package com.example.news.repository;

import com.example.news.PostgresTestConfig;
import com.example.news.model.Article;
import com.example.news.model.Author;
import com.example.news.model.Category;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.MethodOrderer;
import org.junit.jupiter.api.Order;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.TestMethodOrder;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.autoconfigure.jdbc.AutoConfigureTestDatabase;
import org.springframework.boot.test.autoconfigure.orm.jpa.DataJpaTest;
import org.springframework.context.annotation.Import;
import org.springframework.data.domain.PageRequest;
import org.springframework.data.domain.Sort;

import java.util.List;

import static org.junit.jupiter.api.Assertions.assertEquals;

@DataJpaTest
@AutoConfigureTestDatabase(replace = AutoConfigureTestDatabase.Replace.NONE)
@Import(PostgresTestConfig.class)
@TestMethodOrder(MethodOrderer.OrderAnnotation.class)
class ArticleRepositoryTest {

    @Autowired
    private ArticleRepository articles;
    @Autowired
    private CategoryRepository categories;
    @Autowired
    private AuthorRepository authors;

    private Category business;
    private Author lan;

    @BeforeEach
    void setUp() {
        business = category("Kinh tế");
        lan = new Author();
        lan.setName("Lan");
        authors.save(lan);
        article("Giá VÀNG tăng", business);
        article("Bóng đá", category("Thể thao"));
    }

    /**
     * Phải chạy đầu tiên: Hibernate nhớ kiểu tham số từ lần gọi trước, nên lỗi
     * "lower(bytea)" chỉ lộ ra khi keyword null ở ngay lần tìm đầu tiên.
     */
    @Test
    @Order(1)
    void searchWithoutFiltersReturnsEverything() {
        assertEquals(List.of("Bóng đá", "Giá VÀNG tăng"), search(null, null, null));
    }

    @Test
    void searchIgnoresCaseInVietnamese() {
        assertEquals(List.of("Giá VÀNG tăng"), search("giá vàng", null, null));
    }

    @Test
    void searchFiltersByCategoryAndAuthor() {
        assertEquals(List.of("Giá VÀNG tăng"), search(null, business.getId(), lan.getId()));
    }

    private List<String> search(String keyword, Long categoryId, Long authorId) {
        return articles.search(keyword, categoryId, authorId, null, false,
                        PageRequest.of(0, 10, Sort.by("title")))
                .map(Article::getTitle).getContent();
    }

    private Category category(String name) {
        Category category = new Category();
        category.setName(name);
        return categories.save(category);
    }

    private void article(String title, Category category) {
        Article article = new Article();
        article.setTitle(title);
        article.setContent("Nội dung");
        article.setCategory(category);
        article.setAuthor(lan);
        articles.save(article);
    }
}
