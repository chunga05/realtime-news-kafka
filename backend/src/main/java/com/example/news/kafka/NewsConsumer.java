package com.example.news.kafka;

import com.example.news.dto.ArticleEvent;
import com.example.news.service.EventStore;
import com.example.news.sse.SseHub;
import com.fasterxml.jackson.core.JsonProcessingException;
import com.fasterxml.jackson.databind.ObjectMapper;
import org.apache.kafka.clients.consumer.ConsumerRecord;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.kafka.annotation.KafkaListener;
import org.springframework.stereotype.Component;

/** CONSUMER: nhận message từ Kafka, lưu lại rồi phân phối tới các client đang kết nối. */
@Component
public class NewsConsumer {

    private static final Logger log = LoggerFactory.getLogger(NewsConsumer.class);

    private final EventStore eventStore;
    private final SseHub sseHub;
    private final ObjectMapper objectMapper;

    public NewsConsumer(EventStore eventStore, SseHub sseHub, ObjectMapper objectMapper) {
        this.eventStore = eventStore;
        this.sseHub = sseHub;
        this.objectMapper = objectMapper;
    }

    @KafkaListener(topics = "${app.kafka.topic.article-events}")
    public void onArticleEvent(ConsumerRecord<String, String> record) {
        ArticleEvent event;
        String payload;
        try {
            event = objectMapper.readValue(record.value(), ArticleEvent.class);
            payload = objectMapper.writeValueAsString(event);
        } catch (JsonProcessingException ex) {
            log.warn("Skipped unreadable article event at offset={}", record.offset(), ex);
            return;
        }
        if (event.eventId() == null) {
            log.warn("Skipped article event without eventId at offset={}", record.offset());
            return;
        }

        // Lưu trước khi phát; lỗi database được ném ra để Spring Kafka thử lại.
        sseHub.broadcast(eventStore.save(event, payload));

        log.info("Received {} event from topic={}, partition={}, offset={}",
                event.eventType(), record.topic(), record.partition(), record.offset());
    }
}
