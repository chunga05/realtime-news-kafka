package com.example.news.sse;

import com.example.news.model.Role;
import com.example.news.security.CurrentUser;
import com.example.news.security.SessionsRevoked;
import org.junit.jupiter.api.AfterEach;
import org.springframework.security.authentication.TestingAuthenticationToken;
import org.springframework.security.core.context.SecurityContextHolder;
import org.springframework.security.web.method.annotation.AuthenticationPrincipalArgumentResolver;
import java.time.Instant;
import com.example.news.PostgresTestConfig;
import com.example.news.controller.StreamController;
import com.example.news.dto.ArticleEvent;
import com.example.news.dto.ArticleResponse;
import com.example.news.model.ArticleStatus;
import com.example.news.model.StoredEvent;
import com.example.news.repository.StoredEventRepository;
import com.example.news.service.EventStore;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.autoconfigure.jdbc.AutoConfigureTestDatabase;
import org.springframework.boot.test.autoconfigure.orm.jpa.DataJpaTest;
import org.springframework.context.annotation.Import;
import org.springframework.mock.web.MockHttpServletResponse;
import org.springframework.test.web.servlet.MockMvc;
import org.springframework.test.web.servlet.request.MockHttpServletRequestBuilder;
import org.springframework.test.web.servlet.setup.MockMvcBuilders;

import java.time.LocalDateTime;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertTrue;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.get;

@DataJpaTest
@AutoConfigureTestDatabase(replace = AutoConfigureTestDatabase.Replace.NONE)
@Import(PostgresTestConfig.class)
class SseHubTest {

    @Autowired
    private StoredEventRepository repository;

    private EventStore store;
    private SseHub hub;
    private MockMvc mvc;

    @BeforeEach
    void setUp() {
        store = new EventStore(repository, 3, 7);
        hub = new SseHub(store);
        mvc = MockMvcBuilders.standaloneSetup(new StreamController(hub))
                .setCustomArgumentResolvers(new AuthenticationPrincipalArgumentResolver())
                .build();
        loginAs(Instant.now().plusSeconds(60));
    }

    @AfterEach
    void logout() {
        SecurityContextHolder.clearContext();
    }

    private void loginAs(Instant tokenExpiresAt) {
        SecurityContextHolder.getContext().setAuthentication(
                new TestingAuthenticationToken(
                        new CurrentUser(5L, "lan", Role.VIEWER, tokenExpiresAt), null));
    }

    @Test
    void newClientGetsCursorButNoOldEvents() throws Exception {
        save("e1", 1L);

        String body = connect(null, null).getContentAsString();

        assertTrue(body.contains(":connected"));
        assertTrue(body.contains("id:e1"));
        assertFalse(body.contains("event:news"));
    }

    @Test
    void reconnectingClientGetsOnlyMissedEventsInOrder() throws Exception {
        save("e1", 1L);
        save("e2", 1L);
        save("e3", 1L);

        String body = connect("e1", null).getContentAsString();

        assertFalse(body.contains("payload-e1"));
        assertTrue(body.indexOf("payload-e2") > 0);
        assertTrue(body.indexOf("payload-e3") > body.indexOf("payload-e2"));
    }

    @Test
    void unknownCursorReplaysNewestEventsUpToLimit() throws Exception {
        for (int i = 1; i <= 5; i++) {
            save("e" + i, 1L);
        }

        String body = connect("none", null).getContentAsString();

        assertFalse(body.contains("payload-e2"));
        assertTrue(body.contains("payload-e3"));
        assertTrue(body.contains("payload-e5"));
    }

    @Test
    void categoryFilterAppliesToLiveAndReplayedEventsButAdvancesCursor() throws Exception {
        save("e1", 1L);
        save("e2", 2L);
        MockHttpServletResponse response = connect("none", 1L);

        hub.broadcast(save("e3", 2L));
        hub.broadcast(save("e4", 1L));

        String body = response.getContentAsString();
        assertTrue(body.contains("payload-e1"));
        assertFalse(body.contains("payload-e2"));
        assertFalse(body.contains("payload-e3"));
        assertTrue(body.contains("id:e3"));
        assertTrue(body.contains("payload-e4"));
    }

    @Test
    void pingReachesConnectedClients() throws Exception {
        MockHttpServletResponse response = connect(null, null);

        hub.ping();

        assertTrue(response.getContentAsString().contains(":ping"));
    }

    @Test
    void revokedOrExpiredSessionsStopReceivingEvents() throws Exception {
        MockHttpServletResponse revoked = connect(null, null);
        hub.onSessionsRevoked(new SessionsRevoked(99L));
        hub.broadcast(save("e1", 1L));
        hub.onSessionsRevoked(new SessionsRevoked(5L));
        loginAs(Instant.now().minusSeconds(1));
        MockHttpServletResponse expired = connect(null, null);
        hub.ping();

        hub.broadcast(save("e2", 1L));

        assertTrue(revoked.getContentAsString().contains("payload-e1"));
        assertFalse(revoked.getContentAsString().contains("payload-e2"));
        assertFalse(expired.getContentAsString().contains("payload-e2"));
    }

    @Test
    void redeliveredEventIsStoredOnce() {
        assertEquals(save("e1", 1L).getId(), save("e1", 1L).getId());
        assertEquals(1, repository.count());
    }

    @Test
    void cleanupKeepsRecentEvents() {
        save("e1", 1L);

        store.deleteExpired();
        assertEquals(1, repository.count());

        repository.deleteStoredBefore(LocalDateTime.now().plusSeconds(1));
        assertEquals(0, repository.count());
    }

    private StoredEvent save(String eventId, Long categoryId) {
        ArticleResponse article = new ArticleResponse(
                10L, "Tin", "Nội dung", categoryId, "A", 1L, "B", null, null,
                ArticleStatus.PUBLISHED, false, null, null, null, 0L);
        return store.save(new ArticleEvent(eventId, "ARTICLE_CREATED", null, 10L, article),
                "payload-" + eventId);
    }

    private MockHttpServletResponse connect(String lastEventId, Long categoryId) throws Exception {
        MockHttpServletRequestBuilder request = get("/api/stream");
        if (lastEventId != null) {
            request.header("Last-Event-ID", lastEventId);
        }
        if (categoryId != null) {
            request.param("categoryId", categoryId.toString());
        }
        return mvc.perform(request).andReturn().getResponse();
    }
}
