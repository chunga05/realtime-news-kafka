package com.example.news.kafka;

import com.example.news.dto.ArticleEvent;
import com.example.news.sse.SseHub;
import com.fasterxml.jackson.core.JsonProcessingException;
import com.fasterxml.jackson.databind.ObjectMapper;
import org.apache.kafka.clients.consumer.ConsumerRecord;
import org.junit.jupiter.api.Test;

import static org.mockito.ArgumentMatchers.anyString;
import static org.mockito.ArgumentMatchers.eq;
import static org.mockito.Mockito.mock;
import static org.mockito.Mockito.verify;
import static org.mockito.Mockito.when;

class NewsConsumerTest {

    @Test
    void normalizesAndBroadcastsArticleEvent() throws JsonProcessingException {
        SseHub sseHub = mock(SseHub.class);
        ObjectMapper objectMapper = mock(ObjectMapper.class);
        ArticleEvent event =
                new ArticleEvent("event-1", "ARTICLE_CREATED", null, 10L, null);
        when(objectMapper.readValue(anyString(), eq(ArticleEvent.class))).thenReturn(event);
        when(objectMapper.writeValueAsString(event)).thenReturn("{\"eventType\":\"ARTICLE_CREATED\"}");
        NewsConsumer consumer = new NewsConsumer(sseHub, objectMapper);

        consumer.onArticleEvent(new ConsumerRecord<>(
                "news.article.events", 0, 4L, "10", "{\"eventType\":\"ARTICLE_CREATED\"}"));

        verify(sseHub).broadcast("{\"eventType\":\"ARTICLE_CREATED\"}");
    }
}
