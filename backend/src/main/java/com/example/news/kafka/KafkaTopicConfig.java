package com.example.news.kafka;

import org.apache.kafka.clients.admin.NewTopic;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;

@Configuration
public class KafkaTopicConfig {

    @Bean
    public NewTopic articleCreatedTopic(@Value("${app.kafka.topic.article-created}") String name) {
        // TODO: dùng TopicBuilder.name(name).partitions(...).replicas(...).build()
        throw new UnsupportedOperationException("TODO");
    }
}
