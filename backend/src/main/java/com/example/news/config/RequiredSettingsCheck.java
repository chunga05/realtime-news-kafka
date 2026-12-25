package com.example.news.config;

import org.springframework.beans.factory.config.BeanFactoryPostProcessor;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;
import org.springframework.core.env.Environment;
import org.springframework.util.StringUtils;

import java.nio.charset.StandardCharsets;

/**
 * Dừng sớm với thông báo rõ ràng khi thiếu cấu hình bí mật. Nếu không, Spring dùng
 * nguyên văn "${DB_PASSWORD}" làm mật khẩu và chỉ báo lỗi đăng nhập khó hiểu.
 * Thông báo viết không dấu vì console Windows thường không hiển thị đúng tiếng Việt.
 */
@Configuration
public class RequiredSettingsCheck {

    private static final String HINT = " Xem .env.example, dat gia tri trong file .env o thu muc "
            + "goc hoac bang bien moi truong.";

    @Bean
    static BeanFactoryPostProcessor requireSettings(Environment environment) {
        return beanFactory -> {
            if (!StringUtils.hasText(environment.getProperty("DB_PASSWORD"))) {
                throw new IllegalStateException("Thieu DB_PASSWORD." + HINT);
            }
            // HS256 cần khóa ít nhất 256 bit.
            if (environment.getProperty("JWT_SECRET", "")
                    .getBytes(StandardCharsets.UTF_8).length < 32) {
                throw new IllegalStateException(
                        "JWT_SECRET bi thieu hoac ngan hon 32 ky tu." + HINT);
            }
        };
    }
}
