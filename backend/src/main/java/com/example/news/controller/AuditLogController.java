package com.example.news.controller;

import com.example.news.dto.AuditLogResponse;
import com.example.news.dto.PageResponse;
import com.example.news.model.AuditLog;
import com.example.news.repository.AuditLogRepository;
import org.springframework.data.domain.Page;
import org.springframework.data.domain.PageRequest;
import org.springframework.data.domain.Pageable;
import org.springframework.data.domain.Sort;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RestController;

import java.util.Locale;

/** Xem nhật ký thao tác; chỉ ADMIN gọi được (xem SecurityConfig). */
@RestController
@RequestMapping("/api/audit-logs")
public class AuditLogController {

    private final AuditLogRepository logs;

    public AuditLogController(AuditLogRepository logs) {
        this.logs = logs;
    }

    @GetMapping
    public PageResponse<AuditLogResponse> list(
            @RequestParam(required = false) String username,
            @RequestParam(defaultValue = "0") int page,
            @RequestParam(defaultValue = "50") int size) {
        if (page < 0 || size < 1 || size > 100) {
            throw new IllegalArgumentException("page phải >= 0 và size từ 1 đến 100");
        }
        Pageable pageable = PageRequest.of(page, size, Sort.by(Sort.Direction.DESC, "id"));
        Page<AuditLog> result = username == null || username.isBlank()
                ? logs.findAll(pageable)
                : logs.findByUsername(username.trim().toLowerCase(Locale.ROOT), pageable);
        return PageResponse.from(result.map(AuditLogResponse::from));
    }
}
