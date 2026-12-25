package com.example.news.kafka;

import com.example.news.dto.ArticleEvent;
import com.fasterxml.jackson.databind.ObjectMapper;
import org.junit.jupiter.api.Test;
import org.springframework.kafka.core.KafkaTemplate;
import org.springframework.kafka.support.SendResult;

import java.util.concurrent.CompletableFuture;

import static org.mockito.ArgumentMatchers.anyString;
import static org.mockito.ArgumentMatchers.eq;
import static org.mockito.Mockito.mock;
import static org.mockito.Mockito.verify;
import static org.mockito.Mockito.when;

class NewsProducerTest {

    @SuppressWarnings("unchecked")
    @Test
    void sendsArticleEventToConfiguredTopic() {
        KafkaTemplate<String, String> kafkaTemplate = mock(KafkaTemplate.class);
        when(kafkaTemplate.send(eq("news.article.events"), anyString(), anyString()))
                .thenReturn(CompletableFuture.completedFuture(
                        (SendResult<String, String>) null));
        NewsProducer producer =
                new NewsProducer(kafkaTemplate, new ObjectMapper(), "news.article.events");
        ArticleEvent event = new ArticleEvent(
                "event-1", "ARTICLE_CREATED", null, 10L, null);

        producer.send(event);

        verify(kafkaTemplate).send(eq("news.article.events"), eq("10"), anyString());
    }
}
