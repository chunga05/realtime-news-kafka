package com.example.news.dto;

import java.util.List;

public record DashboardResponse(
        long articleCount,
        long categoryCount,
        long authorCount,
        List<ArticleResponse> latestArticles) {
}
