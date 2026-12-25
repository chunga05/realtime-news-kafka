package com.example.news.dto;

import com.example.news.model.ArticleStatus;
import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.NotNull;
import jakarta.validation.constraints.Size;

import java.time.LocalDateTime;

public record ArticleRequest(
        @NotBlank(message = "Tiêu đề không được để trống")
        @Size(max = 255, message = "Tiêu đề tối đa 255 ký tự") String title,
        @NotBlank(message = "Nội dung không được để trống")
        @Size(max = 10000, message = "Nội dung tối đa 10000 ký tự") String content,
        @NotNull(message = "Thiếu categoryId") Long categoryId,
        @NotNull(message = "Thiếu authorId") Long authorId,
        boolean breaking,
        /* Chỉ dùng khi tạo bài: DRAFT (mặc định) hoặc PUBLISHED. */
        ArticleStatus status,
        /* Chỉ dùng khi tạo bài nháp có hẹn giờ. */
        LocalDateTime publishAt,
        /* Bắt buộc khi cập nhật: phiên bản mà người dùng đang sửa. */
        Long version) {
}
