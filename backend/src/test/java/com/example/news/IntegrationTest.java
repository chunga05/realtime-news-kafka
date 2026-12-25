package com.example.news;

import org.junit.jupiter.api.BeforeEach;
import org.springframework.boot.test.autoconfigure.web.servlet.AutoConfigureMockMvc;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.boot.test.mock.mockito.MockBean;
import org.springframework.context.annotation.Import;
import org.springframework.kafka.core.KafkaTemplate;

import java.util.concurrent.CompletableFuture;

import static org.mockito.ArgumentMatchers.anyString;
import static org.mockito.Mockito.when;

/** Ứng dụng đầy đủ với PostgreSQL tạm, không cần Kafka. Các lớp con dùng chung một context. */
@SpringBootTest(properties = {
        "DB_PASSWORD=set-by-testcontainers",
        "JWT_SECRET=test-secret-that-is-at-least-32-characters",
        "ADMIN_USERNAME=admin",
        "ADMIN_PASSWORD=admin-password",
        "app.demo-data=true",
        "spring.kafka.listener.auto-startup=false",
        "spring.kafka.admin.auto-create=false"
})
@AutoConfigureMockMvc
@Import(PostgresTestConfig.class)
public abstract class IntegrationTest {

    @MockBean
    protected KafkaTemplate<String, String> kafkaTemplate;

    @BeforeEach
    void acceptKafkaMessages() {
        when(kafkaTemplate.send(anyString(), anyString(), anyString()))
                .thenReturn(CompletableFuture.completedFuture(null));
    }
}
