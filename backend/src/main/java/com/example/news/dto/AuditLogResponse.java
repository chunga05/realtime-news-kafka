package com.example.news.dto;

import com.example.news.model.AuditAction;
import com.example.news.model.AuditLog;

import java.time.LocalDateTime;

public record AuditLogResponse(Long id, String username, AuditAction action, String targetType,
                               Long targetId, String detail, LocalDateTime createdAt) {

    public static AuditLogResponse from(AuditLog log) {
        return new AuditLogResponse(log.getId(), log.getUsername(), log.getAction(),
                log.getTargetType(), log.getTargetId(), log.getDetail(), log.getCreatedAt());
    }
}
