package com.example.news.config;

import com.example.news.model.Article;
import com.example.news.model.ArticleRevision;
import com.example.news.model.ArticleStatus;
import com.example.news.model.Author;
import com.example.news.model.Category;
import com.example.news.repository.ArticleRepository;
import com.example.news.repository.ArticleRevisionRepository;
import com.example.news.repository.AuthorRepository;
import com.example.news.repository.CategoryRepository;
import org.springframework.boot.CommandLineRunner;
import org.springframework.boot.autoconfigure.condition.ConditionalOnProperty;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;

import java.time.LocalDateTime;

/** Tạo dữ liệu mẫu khi database trống; bật/tắt bằng app.demo-data. */
@Configuration
@ConditionalOnProperty("app.demo-data")
public class DemoDataInitializer {

    @Bean
    CommandLineRunner seedDemoData(CategoryRepository categories, AuthorRepository authors,
                                   ArticleRepository articles,
                                   ArticleRevisionRepository revisions) {
        return args -> {
            if (categories.count() > 0 || authors.count() > 0 || articles.count() > 0) {
                return;
            }

            Category business = category(categories, "Kinh tế", "Tin thị trường và kinh tế");
            Category technology = category(categories, "Công nghệ", "Công nghệ và sản phẩm số");
            Category society = category(categories, "Xã hội", "Tin tức đời sống và xã hội");

            Author minh = author(authors, "Nguyễn Minh", "minh@example.com");
            Author lan = author(authors, "Trần Lan", "lan@example.com");

            article(articles, revisions, "Thị trường ghi nhận tăng trưởng tích cực",
                    "Các doanh nghiệp kỳ vọng hoạt động kinh tế tiếp tục ổn định trong quý tới.",
                    business, minh);
            article(articles, revisions, "Ứng dụng AI hỗ trợ xử lý tin tức",
                    "Hệ thống có khả năng tổng hợp và phân loại dữ liệu thông tin theo thời gian thực.",
                    technology, lan);
            article(articles, revisions, "Địa phương triển khai hoạt động cộng đồng",
                    "Nhiều hoạt động tình nguyện và trải nghiệm dành cho người dân được tổ chức.",
                    society, minh);
        };
    }

    private Category category(CategoryRepository repository, String name, String description) {
        Category category = new Category();
        category.setName(name);
        category.setDescription(description);
        return repository.save(category);
    }

    private Author author(AuthorRepository repository, String name, String email) {
        Author author = new Author();
        author.setName(name);
        author.setEmail(email);
        return repository.save(author);
    }

    private void article(ArticleRepository repository, ArticleRevisionRepository revisions,
                         String title, String content, Category category, Author author) {
        Article article = new Article();
        article.setTitle(title);
        article.setContent(content);
        article.setCategory(category);
        article.setAuthor(author);
        article.setStatus(ArticleStatus.PUBLISHED);
        article.setPublishedAt(LocalDateTime.now());
        revisions.save(ArticleRevision.of(repository.save(article)));
    }
}
