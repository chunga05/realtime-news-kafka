package com.example.news.kafka;

import com.example.news.dto.ArticleEvent;
import com.fasterxml.jackson.databind.ObjectMapper;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.kafka.core.KafkaTemplate;
import org.springframework.stereotype.Component;

/** PRODUCER: gửi message "có bài viết mới" lên Kafka. */
@Component
public class NewsProducer {

    private final KafkaTemplate<String, String> kafkaTemplate;
    private final ObjectMapper objectMapper;
    private final String topic;

    public NewsProducer(KafkaTemplate<String, String> kafkaTemplate,
                        ObjectMapper objectMapper,
                        @Value("${app.kafka.topic.article-created}") String topic) {
        this.kafkaTemplate = kafkaTemplate;
        this.objectMapper = objectMapper;
        this.topic = topic;
    }

    public void sendArticleCreated(ArticleEvent event) {
        // TODO 1: chuyển event sang JSON (objectMapper)
        // TODO 2: kafkaTemplate.send(topic, key, json)  - key gợi ý: id bài viết
        // TODO 3: ghi log kết quả (partition/offset) hoặc lỗi; lỗi Kafka không được làm hỏng việc lưu DB
    }
}
