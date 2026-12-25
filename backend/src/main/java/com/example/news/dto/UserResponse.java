package com.example.news.dto;

import com.example.news.model.AppUser;
import com.example.news.model.Role;

import java.time.LocalDateTime;

public record UserResponse(Long id, String username, Role role, boolean enabled,
                           LocalDateTime createdAt) {

    public static UserResponse from(AppUser user) {
        return new UserResponse(user.getId(), user.getUsername(), user.getRole(),
                user.isEnabled(), user.getCreatedAt());
    }
}
