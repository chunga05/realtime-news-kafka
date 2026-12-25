package com.example.news.model;

import jakarta.persistence.Column;
import jakarta.persistence.Entity;
import jakarta.persistence.GeneratedValue;
import jakarta.persistence.GenerationType;
import jakarta.persistence.Id;

import java.time.LocalDateTime;

/** Event đã nhận từ Kafka, lưu lại để gửi bù cho client bị mất kết nối. */
@Entity
public class StoredEvent {

    /** Tăng dần theo thứ tự consumer nhận event. */
    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;

    @Column(nullable = false, unique = true)
    private String eventId;

    private Long categoryId;

    @Column(nullable = false, length = 100000)
    private String payload;

    @Column(nullable = false)
    private LocalDateTime storedAt;

    protected StoredEvent() {
    }

    public StoredEvent(String eventId, Long categoryId, String payload) {
        this.eventId = eventId;
        this.categoryId = categoryId;
        this.payload = payload;
        this.storedAt = LocalDateTime.now();
    }

    public Long getId() {
        return id;
    }

    public String getEventId() {
        return eventId;
    }

    public Long getCategoryId() {
        return categoryId;
    }

    public String getPayload() {
        return payload;
    }

    public LocalDateTime getStoredAt() {
        return storedAt;
    }
}
