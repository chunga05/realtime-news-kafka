package com.example.news.exception;

import org.springframework.dao.DataIntegrityViolationException;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.MethodArgumentNotValidException;
import org.springframework.web.bind.annotation.ExceptionHandler;
import org.springframework.web.bind.annotation.RestControllerAdvice;

import java.util.Map;

/** Mọi lỗi nên trả về dạng {"message": "..."} để client Python hiển thị. */
@RestControllerAdvice
public class ApiExceptionHandler {

    @ExceptionHandler(NotFoundException.class)
    public ResponseEntity<Map<String, String>> notFound(NotFoundException e) {
        // TODO: trả HTTP 404
        throw new UnsupportedOperationException("TODO");
    }

    @ExceptionHandler(MethodArgumentNotValidException.class)
    public ResponseEntity<Map<String, String>> invalid(MethodArgumentNotValidException e) {
        // TODO: trả HTTP 400, gộp các thông báo lỗi validate
        throw new UnsupportedOperationException("TODO");
    }

    @ExceptionHandler(DataIntegrityViolationException.class)
    public ResponseEntity<Map<String, String>> conflict(DataIntegrityViolationException e) {
        // TODO: trả HTTP 409 (trùng dữ liệu / đang được sử dụng)
        throw new UnsupportedOperationException("TODO");
    }
}
