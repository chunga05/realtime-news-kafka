package com.example.news.controller;

import com.example.news.sse.SseHub;
import org.springframework.http.MediaType;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;
import org.springframework.web.servlet.mvc.method.annotation.SseEmitter;

/** Client mở kết nối tới đây để nhận tin mới theo thời gian thực. */
@RestController
@RequestMapping("/api/stream")
public class StreamController {

    private final SseHub hub;

    public StreamController(SseHub hub) {
        this.hub = hub;
    }

    @GetMapping(produces = MediaType.TEXT_EVENT_STREAM_VALUE)
    public SseEmitter stream() {
        // TODO: trả về hub.subscribe()
        throw new UnsupportedOperationException("TODO");
    }
}
