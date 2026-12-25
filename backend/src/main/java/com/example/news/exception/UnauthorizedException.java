package com.example.news.exception;

/** Đăng nhập không thành công (HTTP 401). */
public class UnauthorizedException extends RuntimeException {
    public UnauthorizedException(String message) {
        super(message);
    }
}
