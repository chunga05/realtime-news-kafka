package com.example.news.sse;

import org.springframework.stereotype.Component;
import org.springframework.web.servlet.mvc.method.annotation.SseEmitter;

import java.util.List;
import java.util.concurrent.CopyOnWriteArrayList;

/** Quản lý các client đang kết nối (Server-Sent Events) và đẩy tin tới tất cả. */
@Component
public class SseHub {

    private final List<SseEmitter> emitters = new CopyOnWriteArrayList<>();

    /** Client mới kết nối. */
    public SseEmitter subscribe() {
        // TODO: tạo SseEmitter (timeout 0L), thêm vào danh sách,
        //       gỡ khỏi danh sách khi onCompletion / onTimeout / onError
        throw new UnsupportedOperationException("TODO");
    }

    /** Gửi 1 tin JSON tới tất cả client (event name gợi ý: "news"). */
    public void broadcast(String json) {
        // TODO: duyệt emitters, emitter.send(...), client lỗi thì gỡ ra
    }

    // TODO (tuỳ chọn): gửi "ping" định kỳ bằng @Scheduled để giữ kết nối
}
