package com.example.news.config;

import org.springframework.beans.factory.config.BeanFactoryPostProcessor;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;
import org.springframework.core.env.Environment;
import org.springframework.util.StringUtils;

/**
 * Dừng sớm với thông báo rõ ràng khi thiếu mật khẩu database. Nếu không, Spring dùng
 * nguyên văn "${DB_PASSWORD}" làm mật khẩu và chỉ báo lỗi đăng nhập khó hiểu.
 */
@Configuration
public class DatabaseSettingsCheck {

    @Bean
    static BeanFactoryPostProcessor requireDatabasePassword(Environment environment) {
        return beanFactory -> {
            if (!StringUtils.hasText(environment.getProperty("DB_PASSWORD"))) {
                // Không dấu vì console Windows thường không hiển thị đúng tiếng Việt.
                throw new IllegalStateException(
                        "Thieu DB_PASSWORD. Hay chep .env.example thanh .env o thu muc goc "
                                + "roi dat mat khau, hoac dat bien moi truong DB_PASSWORD.");
            }
        };
    }
}
