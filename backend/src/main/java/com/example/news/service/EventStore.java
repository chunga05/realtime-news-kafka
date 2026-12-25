package com.example.news.service;

import com.example.news.dto.ArticleEvent;
import com.example.news.model.StoredEvent;
import com.example.news.repository.StoredEventRepository;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.data.domain.Limit;
import org.springframework.scheduling.annotation.Scheduled;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.time.LocalDateTime;
import java.util.ArrayList;
import java.util.Collections;
import java.util.List;

/** Lưu event và tìm các event mà client đã bỏ lỡ. */
@Service
public class EventStore {

    /** Con trỏ cấp cho client khi chưa có event nào được lưu. */
    static final String EMPTY_CURSOR = "none";

    private final StoredEventRepository events;
    private final int replayLimit;
    private final int retentionDays;

    public EventStore(StoredEventRepository events,
                      @Value("${app.events.replay-limit}") int replayLimit,
                      @Value("${app.events.retention-days}") int retentionDays) {
        this.events = events;
        this.replayLimit = replayLimit;
        this.retentionDays = retentionDays;
    }

    /** Kafka có thể giao lại một message, nên event đã lưu thì dùng lại bản cũ. */
    @Transactional
    public StoredEvent save(ArticleEvent event, String payload) {
        return events.findByEventId(event.eventId()).orElseGet(() -> {
            Long categoryId = event.article() == null ? null : event.article().categoryId();
            return events.save(new StoredEvent(event.eventId(), categoryId, payload));
        });
    }

    @Transactional(readOnly = true)
    public String latestCursor() {
        return events.findFirstByOrderByIdDesc()
                .map(StoredEvent::getEventId)
                .orElse(EMPTY_CURSOR);
    }

    /**
     * Các event sau con trỏ, cũ trước mới sau. Con trỏ lạ (database đã tạo lại hoặc event
     * đã bị dọn) thì trả mọi event còn lưu; client tự bỏ những event đã nhận.
     */
    @Transactional(readOnly = true)
    public List<StoredEvent> findAfter(String cursor) {
        long afterId = events.findByEventId(cursor).map(StoredEvent::getId).orElse(0L);
        List<StoredEvent> missed = new ArrayList<>(
                events.findByIdGreaterThanOrderByIdDesc(afterId, Limit.of(replayLimit)));
        Collections.reverse(missed);
        return missed;
    }

    @Scheduled(fixedDelayString = "PT1H")
    @Transactional
    public void deleteExpired() {
        events.deleteStoredBefore(LocalDateTime.now().minusDays(retentionDays));
    }
}
