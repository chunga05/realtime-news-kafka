package com.example.news.dto;

import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.NotNull;

public record ArticleRequest(
        @NotBlank(message = "Tiêu đề không được để trống") String title,
        @NotBlank(message = "Nội dung không được để trống") String content,
        @NotNull(message = "Thiếu categoryId") Long categoryId,
        @NotNull(message = "Thiếu authorId") Long authorId) {
}
