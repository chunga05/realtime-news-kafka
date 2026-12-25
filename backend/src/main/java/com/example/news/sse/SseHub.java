package com.example.news.sse;

import com.example.news.security.CurrentUser;
import com.example.news.security.SessionsRevoked;
import org.springframework.transaction.event.TransactionalEventListener;
import com.example.news.model.StoredEvent;
import com.example.news.service.EventStore;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.scheduling.annotation.Scheduled;
import org.springframework.stereotype.Component;
import org.springframework.web.servlet.mvc.method.annotation.SseEmitter;
import org.springframework.web.servlet.mvc.method.annotation.SseEmitter.SseEventBuilder;

import java.io.IOException;
import java.time.Instant;
import java.util.List;
import java.util.concurrent.CopyOnWriteArrayList;

/** Quản lý các client đang kết nối (Server-Sent Events) và đẩy tin tới tất cả. */
@Component
public class SseHub {

    private static final Logger log = LoggerFactory.getLogger(SseHub.class);

    /** categoryId null nghĩa là theo dõi mọi chuyên mục. */
    private record Client(SseEmitter emitter, Long categoryId, CurrentUser user) {
    }

    private final EventStore eventStore;
    private final List<Client> clients = new CopyOnWriteArrayList<>();

    public SseHub(EventStore eventStore) {
        this.eventStore = eventStore;
    }

    /**
     * Client mới kết nối; có lastEventId thì gửi bù các event đã lỡ.
     * Khóa chung với broadcast để không event nào lọt giữa lúc gửi bù và lúc đăng ký.
     */
    public synchronized SseEmitter subscribe(CurrentUser user, String lastEventId,
                                             Long categoryId) {
        SseEmitter emitter = new SseEmitter(0L);
        Client client = new Client(emitter, categoryId, user);

        Runnable removeClient = () -> {
            if (clients.remove(client)) {
                log.info("SSE client disconnected; current clients={}", clients.size());
            }
        };
        emitter.onCompletion(removeClient);
        emitter.onTimeout(removeClient);
        emitter.onError(ex -> removeClient.run());

        // Gửi ngay một comment để HTTP header tới client; nếu không, client phải chờ
        // event đầu tiên mới biết đã kết nối.
        int replayed = 0;
        try {
            SseEventBuilder hello = SseEmitter.event().comment("connected");
            if (lastEventId == null || lastEventId.isBlank()) {
                // Cấp con trỏ để client mất kết nối trước event đầu tiên vẫn được gửi bù.
                emitter.send(hello.id(eventStore.latestCursor()));
            } else {
                emitter.send(hello);
                for (StoredEvent event : eventStore.findAfter(lastEventId)) {
                    emitter.send(message(client, event));
                    replayed++;
                }
            }
        } catch (IOException ex) {
            emitter.completeWithError(ex);
            return emitter;
        }

        clients.add(client);
        log.info("SSE client subscribed; categoryId={}, replayed={}, current clients={}",
                categoryId, replayed, clients.size());
        return emitter;
    }

    /** Gửi một event tới các client đang theo dõi chuyên mục của event đó. */
    public synchronized void broadcast(StoredEvent event) {
        for (Client client : clients) {
            send(client, message(client, event));
        }
    }

    /** Tài khoản bị khóa, đổi quyền hoặc đổi mật khẩu: đóng ngay các kết nối đang mở. */
    @TransactionalEventListener
    public void onSessionsRevoked(SessionsRevoked event) {
        for (Client client : clients) {
            if (client.user().id().equals(event.userId())) {
                close(client);
            }
        }
    }

    private void close(Client client) {
        clients.remove(client);
        client.emitter().complete();
    }

    /** Giữ kết nối, phát hiện kết nối đã chết và đóng kết nối có token hết hạn. */
    @Scheduled(fixedRateString = "${app.sse.ping-interval-ms}")
    public void ping() {
        Instant now = Instant.now();
        for (Client client : clients) {
            if (client.user().tokenExpiresAt().isBefore(now)) {
                close(client);
            } else {
                send(client, SseEmitter.event().comment("ping"));
            }
        }
    }

    /**
     * Event ngoài chuyên mục đang theo dõi chỉ gửi id: client không hiển thị gì
     * nhưng con trỏ vẫn tiến, nên lần gửi bù sau không phát lại event cũ.
     */
    private SseEventBuilder message(Client client, StoredEvent event) {
        SseEventBuilder message = SseEmitter.event().id(event.getEventId());
        if (client.categoryId() == null || client.categoryId().equals(event.getCategoryId())) {
            message.name("news").data(event.getPayload());
        }
        return message;
    }

    private void send(Client client, SseEventBuilder message) {
        try {
            client.emitter().send(message);
        } catch (Exception ex) {
            clients.remove(client);
            log.info("SSE client unreachable; removed. Current clients={} ({})",
                    clients.size(), ex.toString());
        }
    }
}
