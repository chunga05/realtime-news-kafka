package com.example.news.sse;

import com.example.news.controller.StreamController;
import org.junit.jupiter.api.Test;
import org.springframework.test.web.servlet.MockMvc;
import org.springframework.test.web.servlet.setup.MockMvcBuilders;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertTrue;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.get;

class SseHubTest {

    @Test
    void sendsCommentImmediatelyThenBroadcastsNews() throws Exception {
        SseHub hub = new SseHub();
        MockMvc mvc = MockMvcBuilders.standaloneSetup(new StreamController(hub)).build();

        var response = mvc.perform(get("/api/stream")).andReturn().getResponse();
        assertEquals(":connected", response.getContentAsString().trim());

        hub.broadcast("{}");
        assertTrue(response.getContentAsString().contains("event:news\ndata:{}"));
    }
}
