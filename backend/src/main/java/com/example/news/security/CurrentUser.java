package com.example.news.security;

import com.example.news.model.Role;

import java.time.Instant;

/** Người dùng của request hiện tại; lấy bằng @AuthenticationPrincipal. */
public record CurrentUser(Long id, String username, Role role, Instant tokenExpiresAt) {

    /** VIEWER chỉ được thấy bài đã đăng. */
    public boolean canEdit() {
        return role != Role.VIEWER;
    }
}
