package com.example.news.exception;

/** Thao tác không hợp với trạng thái hiện tại của dữ liệu (HTTP 409). */
public class ConflictException extends RuntimeException {
    public ConflictException(String message) {
        super(message);
    }
}
