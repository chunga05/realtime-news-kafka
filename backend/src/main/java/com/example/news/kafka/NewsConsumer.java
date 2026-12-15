package com.example.news.kafka;

import com.example.news.sse.SseHub;
import org.springframework.stereotype.Component;

/** CONSUMER: nhận message từ Kafka rồi phân phối tới các client đang kết nối. */
@Component
public class NewsConsumer {

    private final SseHub sseHub;

    public NewsConsumer(SseHub sseHub) {
        this.sseHub = sseHub;
    }

    // TODO: thêm @KafkaListener(topics = "${app.kafka.topic.article-created}")
    public void onArticleCreated(String json) {
        // TODO: ghi log và gọi sseHub.broadcast(json)
    }
}
