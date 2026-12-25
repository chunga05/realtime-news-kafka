package com.example.news.kafka;

import com.example.news.dto.ArticleEvent;
import com.example.news.model.StoredEvent;
import com.example.news.service.EventStore;
import com.example.news.sse.SseHub;
import com.fasterxml.jackson.databind.ObjectMapper;
import org.apache.kafka.clients.consumer.ConsumerRecord;
import org.junit.jupiter.api.Test;

import static org.mockito.ArgumentMatchers.anyString;
import static org.mockito.ArgumentMatchers.eq;
import static org.mockito.Mockito.mock;
import static org.mockito.Mockito.verify;
import static org.mockito.Mockito.verifyNoInteractions;
import static org.mockito.Mockito.when;

class NewsConsumerTest {

    private final EventStore eventStore = mock(EventStore.class);
    private final SseHub sseHub = mock(SseHub.class);
    private final NewsConsumer consumer =
            new NewsConsumer(eventStore, sseHub, new ObjectMapper());

    @Test
    void storesThenBroadcastsArticleEvent() {
        ArticleEvent event =
                new ArticleEvent("event-1", "ARTICLE_CREATED", null, 10L, null);
        StoredEvent stored = new StoredEvent("event-1", null, "{}");
        when(eventStore.save(eq(event), anyString())).thenReturn(stored);

        receive("{\"eventId\":\"event-1\",\"eventType\":\"ARTICLE_CREATED\",\"articleId\":10}");

        verify(sseHub).broadcast(stored);
    }

    @Test
    void skipsUnreadableMessagesAndEventsWithoutId() {
        receive("not json");
        receive("{\"eventType\":\"ARTICLE_CREATED\"}");

        verifyNoInteractions(eventStore, sseHub);
    }

    private void receive(String value) {
        consumer.onArticleEvent(new ConsumerRecord<>("news.article.events", 0, 4L, "10", value));
    }
}
