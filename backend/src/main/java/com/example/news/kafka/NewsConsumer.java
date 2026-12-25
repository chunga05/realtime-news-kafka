package com.example.news.kafka;

import com.example.news.dto.ArticleEvent;
import com.example.news.sse.SseHub;
import com.fasterxml.jackson.databind.ObjectMapper;
import org.apache.kafka.clients.consumer.ConsumerRecord;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.kafka.annotation.KafkaListener;
import org.springframework.stereotype.Component;

/** CONSUMER: nhận message từ Kafka rồi phân phối tới các client đang kết nối. */
@Component
public class NewsConsumer {

    private static final Logger log = LoggerFactory.getLogger(NewsConsumer.class);

    private final SseHub sseHub;
    private final ObjectMapper objectMapper;

    public NewsConsumer(SseHub sseHub, ObjectMapper objectMapper) {
        this.sseHub = sseHub;
        this.objectMapper = objectMapper;
    }

    @KafkaListener(topics = "${app.kafka.topic.article-events}")
    public void onArticleEvent(ConsumerRecord<String, String> record) {
        String eventType = "UNKNOWN";
        try {
            ArticleEvent event = objectMapper.readValue(record.value(), ArticleEvent.class);
            eventType = event.eventType();
            sseHub.broadcast(objectMapper.writeValueAsString(event));
        } catch (Exception ex) {
            log.warn("Unable to normalize article event from {}", record.value(), ex);
            sseHub.broadcast(record.value());
        }

        log.info("Received {} event from topic={}, partition={}, offset={}",
                eventType, record.topic(), record.partition(), record.offset());
    }
}
