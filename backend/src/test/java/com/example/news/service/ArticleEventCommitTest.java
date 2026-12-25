package com.example.news.service;

import com.example.news.IntegrationTest;
import com.example.news.dto.ArticleEvent;
import com.example.news.dto.ArticleRequest;
import com.example.news.dto.ArticleResponse;
import com.example.news.model.ArticleStatus;
import com.example.news.repository.ArticleRepository;
import com.fasterxml.jackson.databind.ObjectMapper;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import org.mockito.ArgumentCaptor;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.transaction.support.TransactionTemplate;


import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertTrue;
import static org.mockito.ArgumentMatchers.anyString;
import static org.mockito.Mockito.never;
import static org.mockito.Mockito.verify;

/** Kiểm tra event chỉ lên Kafka sau khi commit (không cần Kafka, chỉ cần Docker cho PostgreSQL). */
class ArticleEventCommitTest extends IntegrationTest {

    @Autowired
    private ArticleService service;
    @Autowired
    private ArticleRepository articles;
    @Autowired
    private TransactionTemplate transaction;
    @Autowired
    private ObjectMapper objectMapper;

    private ArticleResponse existing;

    @BeforeEach
    void setUp() {
        existing = transaction.execute(status ->
                ArticleResponse.from(articles.findAll().get(0)));
    }

    private ArticleRequest request(String title) {
        return new ArticleRequest(title, "Nội dung", existing.categoryId(), existing.authorId(),
                false, ArticleStatus.PUBLISHED, null, existing.version());
    }

    @Test
    void sendsNothingBeforeCommitOrAfterRollback() {
        transaction.executeWithoutResult(status -> {
            service.create(request("Bài bị rollback"));
            status.setRollbackOnly();
        });

        verify(kafkaTemplate, never()).send(anyString(), anyString(), anyString());
    }

    @Test
    void sendsAfterCommitWithFreshUpdatedAt() throws Exception {
        transaction.executeWithoutResult(status -> {
            service.update(existing.id(), request("Tiêu đề mới"));
            verify(kafkaTemplate, never()).send(anyString(), anyString(), anyString());
        });

        ArgumentCaptor<String> json = ArgumentCaptor.forClass(String.class);
        verify(kafkaTemplate).send(anyString(), anyString(), json.capture());
        ArticleEvent event = objectMapper.readValue(json.getValue(), ArticleEvent.class);
        assertEquals("ARTICLE_UPDATED", event.eventType());
        assertTrue(event.article().updatedAt().isAfter(existing.updatedAt()));
    }
}
