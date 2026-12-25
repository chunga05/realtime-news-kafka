package com.example.news.repository;

import com.example.news.model.StoredEvent;
import org.springframework.data.domain.Limit;
import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.data.jpa.repository.Modifying;
import org.springframework.data.jpa.repository.Query;
import org.springframework.data.repository.query.Param;

import java.time.LocalDateTime;
import java.util.List;
import java.util.Optional;

public interface StoredEventRepository extends JpaRepository<StoredEvent, Long> {

    Optional<StoredEvent> findByEventId(String eventId);

    Optional<StoredEvent> findFirstByOrderByIdDesc();

    List<StoredEvent> findByIdGreaterThanOrderByIdDesc(Long id, Limit limit);

    @Modifying
    @Query("delete from StoredEvent e where e.storedAt < :before")
    int deleteStoredBefore(@Param("before") LocalDateTime before);
}
