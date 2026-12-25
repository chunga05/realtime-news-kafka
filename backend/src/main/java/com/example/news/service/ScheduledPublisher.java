package com.example.news.service;

import com.example.news.repository.ArticleRepository;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.scheduling.annotation.Scheduled;
import org.springframework.stereotype.Component;

import java.time.LocalDateTime;

/** Tự đăng các bài nháp đã tới giờ hẹn, kể cả bài tới giờ trong lúc backend tắt. */
@Component
public class ScheduledPublisher {

    private static final Logger log = LoggerFactory.getLogger(ScheduledPublisher.class);

    private final ArticleRepository articles;
    private final ArticleService service;

    public ScheduledPublisher(ArticleRepository articles, ArticleService service) {
        this.articles = articles;
        this.service = service;
    }

    @Scheduled(fixedDelayString = "${app.publish.check-interval-ms}")
    public void publishDueArticles() {
        for (Long id : articles.findIdsDueForPublishing(LocalDateTime.now())) {
            try {
                if (service.publishIfDue(id)) {
                    log.info("Published scheduled article id={}", id);
                }
            } catch (RuntimeException ex) {
                // Một bài lỗi (vd. đang được sửa cùng lúc) không chặn các bài khác; lần sau thử lại.
                log.warn("Unable to publish scheduled article id={}", id, ex);
            }
        }
    }
}
