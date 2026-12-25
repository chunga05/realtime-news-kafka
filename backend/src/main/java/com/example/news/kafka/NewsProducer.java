package com.example.news.kafka;

import com.example.news.dto.ArticleEvent;
import com.fasterxml.jackson.databind.ObjectMapper;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.kafka.core.KafkaTemplate;
import org.springframework.stereotype.Component;
import org.springframework.transaction.event.TransactionPhase;
import org.springframework.transaction.event.TransactionalEventListener;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;

@Component
public class NewsProducer {

    private static final Logger log = LoggerFactory.getLogger(NewsProducer.class);

    private final KafkaTemplate<String, String> kafkaTemplate;
    private final ObjectMapper objectMapper;
    private final String topic;

    public NewsProducer(KafkaTemplate<String, String> kafkaTemplate,
                        ObjectMapper objectMapper,
                        @Value("${app.kafka.topic.article-events}") String topic) {
        this.kafkaTemplate = kafkaTemplate;
        this.objectMapper = objectMapper;
        this.topic = topic;
    }

    /** Chỉ gửi khi dữ liệu đã commit, tránh báo tin cho thay đổi bị rollback. */
    @TransactionalEventListener(phase = TransactionPhase.AFTER_COMMIT)
    public void send(ArticleEvent event) {
        try {
            if (event == null) {
                log.error("Cannot send null article event to topic {}", topic);
                return;
            }

            String json = objectMapper.writeValueAsString(event);
            String key = event.articleId() == null ? null : String.valueOf(event.articleId());

            kafkaTemplate.send(topic, key, json).whenComplete((result, ex) -> {
                if (ex != null) {
                    log.error("Failed to send {} event to topic {}", event.eventType(), topic, ex);
                    return;
                }

                if (result != null && result.getRecordMetadata() != null) {
                    log.info("Sent {} event to topic={}, partition={}, offset={}",
                            event.eventType(),
                            topic,
                            result.getRecordMetadata().partition(),
                            result.getRecordMetadata().offset());
                } else {
                    log.info("Sent {} event to topic={} (metadata unavailable)",
                            event.eventType(), topic);
                }
            });
        } catch (Exception ex) {
            log.error("Failed to serialize or send article event to topic {}", topic, ex);
        }
    }
}
