package com.example.news.service;

import com.example.news.model.AuditAction;
import com.example.news.model.AuditLog;
import com.example.news.repository.AuditLogRepository;
import com.example.news.security.CurrentUser;
import org.springframework.security.core.Authentication;
import org.springframework.security.core.context.SecurityContextHolder;
import org.springframework.stereotype.Service;

/**
 * Ghi nhật ký thao tác. Khi gọi trong một transaction, dòng nhật ký được lưu hoặc hủy
 * cùng với thao tác đó.
 */
@Service
public class AuditService {

    /** Thao tác không do người dùng thực hiện, vd. tự đăng bài tới giờ hẹn. */
    static final String SYSTEM = "system";

    private final AuditLogRepository logs;

    public AuditService(AuditLogRepository logs) {
        this.logs = logs;
    }

    public void record(AuditAction action, String targetType, Long targetId, String detail) {
        recordAs(currentUsername(), action, targetType, targetId, detail);
    }

    public void recordAs(String username, AuditAction action, String targetType, Long targetId,
                         String detail) {
        logs.save(new AuditLog(username, action, targetType, targetId, detail));
    }

    private static String currentUsername() {
        Authentication auth = SecurityContextHolder.getContext().getAuthentication();
        return auth != null && auth.getPrincipal() instanceof CurrentUser user
                ? user.username()
                : SYSTEM;
    }
}
