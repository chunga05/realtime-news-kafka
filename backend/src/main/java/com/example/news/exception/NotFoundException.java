package com.example.news.exception;

public class NotFoundException extends RuntimeException {
    public NotFoundException(String what, Long id) {
        super(what + " với id=" + id + " không tồn tại");
    }
}
