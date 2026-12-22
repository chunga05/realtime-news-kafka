package com.example.news.kafka;

import com.example.news.dto.ArticleEvent;
import com.fasterxml.jackson.databind.ObjectMapper;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.kafka.core.KafkaTemplate;
import org.springframework.stereotype.Component;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;

/** PRODUCER: gửi message "có bài viết mới" lên Kafka. */
@Component
public class NewsProducer {

    private static final Logger log = LoggerFactory.getLogger(NewsProducer.class);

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
        try {
            if (event == null) {
                log.error("Cannot send null article-created event to topic {}", topic);
                return;
            }

            String json = objectMapper.writeValueAsString(event);
            String key = event.id() == null ? null : String.valueOf(event.id());

            kafkaTemplate.send(topic, key, json).whenComplete((result, ex) -> {
                if (ex != null) {
                    log.error("Failed to send article-created event to topic {}", topic, ex);
                    return;
                }

                if (result != null && result.getRecordMetadata() != null) {
                    log.info("Sent article-created event to topic={}, partition={}, offset={}",
                            topic,
                            result.getRecordMetadata().partition(),
                            result.getRecordMetadata().offset());
                } else {
                    log.info("Sent article-created event to topic={} (metadata unavailable)", topic);
                }
            });
        } catch (Exception ex) {
            log.error("Failed to serialize or send article-created event to topic {}", topic, ex);
        }
    }
}
