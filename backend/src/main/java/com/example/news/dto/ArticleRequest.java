package com.example.news.dto;

import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.NotNull;
import jakarta.validation.constraints.Size;

public record ArticleRequest(
        @NotBlank(message = "Tiêu đề không được để trống")
        @Size(max = 255, message = "Tiêu đề tối đa 255 ký tự") String title,
        @NotBlank(message = "Nội dung không được để trống")
        @Size(max = 10000, message = "Nội dung tối đa 10000 ký tự") String content,
        @NotNull(message = "Thiếu categoryId") Long categoryId,
        @NotNull(message = "Thiếu authorId") Long authorId) {
}
