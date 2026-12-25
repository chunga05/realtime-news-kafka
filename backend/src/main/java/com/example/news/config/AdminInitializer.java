package com.example.news.config;

import com.example.news.model.Role;
import com.example.news.repository.AppUserRepository;
import com.example.news.service.UserService;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.boot.CommandLineRunner;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;
import org.springframework.util.StringUtils;

/** Tạo tài khoản ADMIN đầu tiên khi chưa có tài khoản nào; sau đó cấu hình này không còn tác dụng. */
@Configuration
public class AdminInitializer {

    private static final Logger log = LoggerFactory.getLogger(AdminInitializer.class);

    @Bean
    CommandLineRunner createFirstAdmin(AppUserRepository users, UserService service,
                                       @Value("${ADMIN_USERNAME:admin}") String username,
                                       @Value("${ADMIN_PASSWORD:}") String password) {
        return args -> {
            if (users.count() > 0) {
                return;
            }
            if (!StringUtils.hasText(password)) {
                throw new IllegalStateException("Chua co tai khoan nao. Hay dat ADMIN_PASSWORD "
                        + "(it nhat 8 ky tu) trong file .env de tao tai khoan ADMIN dau tien.");
            }
            service.create(username, password, Role.ADMIN);
            log.info("Created first admin account: {}", username);
        };
    }
}
