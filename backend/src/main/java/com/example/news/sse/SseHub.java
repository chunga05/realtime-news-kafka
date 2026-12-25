package com.example.news.sse;

import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.stereotype.Component;
import org.springframework.web.servlet.mvc.method.annotation.SseEmitter;

import java.io.IOException;
import java.util.List;
import java.util.concurrent.CopyOnWriteArrayList;

/** Quản lý các client đang kết nối (Server-Sent Events) và đẩy tin tới tất cả. */
@Component
public class SseHub {

    private static final Logger log = LoggerFactory.getLogger(SseHub.class);

    private final List<SseEmitter> emitters = new CopyOnWriteArrayList<>();

    /** Client mới kết nối. */
    public SseEmitter subscribe() {
        SseEmitter emitter = new SseEmitter(0L);
        emitters.add(emitter);

        Runnable removeEmitter = () -> {
            emitters.remove(emitter);
            log.info("SSE client disconnected; current clients={}", emitters.size());
        };
        emitter.onCompletion(removeEmitter);
        emitter.onTimeout(removeEmitter);
        emitter.onError(ex -> removeEmitter.run());

        // Gửi ngay một comment để HTTP header tới client; nếu không, client phải chờ
        // event đầu tiên mới biết đã kết nối.
        try {
            emitter.send(SseEmitter.event().comment("connected"));
        } catch (IOException ex) {
            emitters.remove(emitter);
            emitter.completeWithError(ex);
            return emitter;
        }

        log.info("SSE client subscribed; current clients={}", emitters.size());
        return emitter;
    }

    /** Gửi 1 tin JSON tới tất cả client (event name gợi ý: "news"). */
    public void broadcast(String json) {
        for (SseEmitter emitter : emitters) {
            try {
                emitter.send(SseEmitter.event().name("news").data(json));
            } catch (IOException ex) {
                emitters.remove(emitter);
                log.warn("Failed to send SSE event; removed client. Current clients={}",
                        emitters.size(),
                        ex);
            } catch (Exception ex) {
                emitters.remove(emitter);
                log.warn("Failed to send SSE event; removed client. Current clients={}",
                        emitters.size(),
                        ex);
            }
        }
    }

    // TODO (tuỳ chọn): gửi "ping" định kỳ bằng @Scheduled để giữ kết nối
}
