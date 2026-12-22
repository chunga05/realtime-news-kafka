package com.example.news.kafka;

import com.example.news.sse.SseHub;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.kafka.annotation.KafkaListener;
import org.springframework.stereotype.Component;

/** CONSUMER: nhận message từ Kafka rồi phân phối tới các client đang kết nối. */
@Component
public class NewsConsumer {

    private static final Logger log = LoggerFactory.getLogger(NewsConsumer.class);

    private final SseHub sseHub;

    public NewsConsumer(SseHub sseHub) {
        this.sseHub = sseHub;
    }

    @KafkaListener(topics = "${app.kafka.topic.article-created}")
    public void onArticleCreated(String json) {
        log.info("Received article-created message from Kafka: {}", json);
        sseHub.broadcast(json);
    }
}
