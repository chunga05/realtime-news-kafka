package com.example.news.security;

/** Mọi phiên của tài khoản này không còn hiệu lực; kết nối realtime phải đóng lại. */
public record SessionsRevoked(Long userId) {
}
