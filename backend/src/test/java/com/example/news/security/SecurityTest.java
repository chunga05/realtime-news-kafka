package com.example.news.security;

import com.example.news.IntegrationTest;
import com.example.news.model.Role;
import com.example.news.repository.AppUserRepository;
import com.example.news.service.UserService;
import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.ObjectMapper;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.http.HttpMethod;
import org.springframework.http.MediaType;
import org.springframework.mock.web.MockHttpServletResponse;
import org.springframework.test.web.servlet.MockMvc;
import org.springframework.test.web.servlet.request.MockHttpServletRequestBuilder;

import java.nio.charset.StandardCharsets;
import java.util.List;
import java.util.Map;
import java.util.UUID;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertNotEquals;
import static org.junit.jupiter.api.Assertions.assertTrue;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.request;

/** Gọi API qua đúng chuỗi bảo mật thật, bằng token lấy từ đăng nhập. */
class SecurityTest extends IntegrationTest {

    private static final String PASSWORD = "mat-khau-123";

    @Autowired
    private MockMvc mvc;
    @Autowired
    private ObjectMapper mapper;
    @Autowired
    private UserService service;
    @Autowired
    private AppUserRepository users;

    private String admin;
    private String editor;
    private String viewer;
    private String viewerName;
    private long viewerId;

    @BeforeEach
    void setUp() throws Exception {
        admin = token("admin", "admin-password");
        editor = token(newUser(Role.EDITOR), PASSWORD);
        viewerName = newUser(Role.VIEWER);
        viewerId = users.findByUsername(viewerName).orElseThrow().getId();
        viewer = token(viewerName, PASSWORD);
    }

    @Test
    void everythingExceptLoginRequiresToken() throws Exception {
        for (String path : List.of("/api/articles", "/api/categories", "/api/dashboard/stats",
                "/api/stream", "/api/users", "/api/khong-co")) {
            assertEquals(401, call(HttpMethod.GET, path, null, null).getStatus(), path);
        }
        assertEquals(401, call(HttpMethod.GET, "/api/articles", editor + "x", null).getStatus());
    }

    @Test
    void viewerCallingWriteApisDirectlyIsForbidden() throws Exception {
        long id = createArticle("PUBLISHED");
        assertEquals(403, call(HttpMethod.DELETE, "/api/articles/" + id, viewer, null).getStatus());
        assertEquals(403, call(HttpMethod.POST, "/api/articles", viewer, article("x", null)).getStatus());
        assertEquals(403, call(HttpMethod.PUT, "/api/articles/" + id, viewer, article("x", null)).getStatus());
        assertEquals(403, call(HttpMethod.POST, "/api/articles/" + id + "/archive?version=0", viewer, null).getStatus());
        assertEquals(403, call(HttpMethod.GET, "/api/articles/" + id + "/revisions", viewer, null).getStatus());
        assertEquals(403, call(HttpMethod.POST, "/api/categories", viewer, Map.of("name", "x")).getStatus());
        assertEquals(403, call(HttpMethod.DELETE, "/api/authors/1", viewer, null).getStatus());
        assertEquals(200, call(HttpMethod.GET, "/api/articles/" + id, viewer, null).getStatus());
    }

    @Test
    void viewerSeesOnlyPublishedArticles() throws Exception {
        long draft = createArticle("DRAFT");
        long trashed = createArticle("PUBLISHED");
        call(HttpMethod.DELETE, "/api/articles/" + trashed, editor, null);

        assertEquals(404, call(HttpMethod.GET, "/api/articles/" + draft, viewer, null).getStatus());
        assertEquals(404, call(HttpMethod.GET, "/api/articles/" + trashed, viewer, null).getStatus());
        for (String query : List.of("", "&status=DRAFT", "&trash=true")) {
            JsonNode page = json(call(HttpMethod.GET, "/api/articles?size=100" + query, viewer, null));
            assertTrue(page.get("totalElements").asInt() > 0);
            page.get("items").forEach(item -> {
                assertEquals("PUBLISHED", item.get("status").asText());
                assertTrue(item.get("deletedAt").isNull());
            });
        }
        assertEquals(200, call(HttpMethod.GET, "/api/articles/" + draft, editor, null).getStatus());
    }

    @Test
    void editorCannotPurgeOrManageAccounts() throws Exception {
        long id = createArticle("DRAFT");
        assertEquals(204, call(HttpMethod.DELETE, "/api/articles/" + id, editor, null).getStatus());
        assertEquals(403, call(HttpMethod.DELETE, "/api/articles/" + id + "/permanent", editor, null).getStatus());
        assertEquals(403, call(HttpMethod.GET, "/api/users", editor, null).getStatus());
        assertEquals(403, call(HttpMethod.GET, "/api/audit-logs", editor, null).getStatus());
        assertEquals(403, call(HttpMethod.PUT, "/api/users/" + viewerId, editor,
                Map.of("role", "ADMIN", "enabled", true)).getStatus());
        assertEquals(204, call(HttpMethod.DELETE, "/api/articles/" + id + "/permanent", admin, null).getStatus());
    }

    @Test
    void lockingOrChangingRoleTakesEffectImmediately() throws Exception {
        assertEquals(200, update(viewerId, "EDITOR", true).getStatus());
        assertEquals(401, call(HttpMethod.GET, "/api/articles", viewer, null).getStatus());

        String promoted = token(viewerName, PASSWORD);
        assertEquals(201, call(HttpMethod.POST, "/api/articles", promoted, article("x", null)).getStatus());

        assertEquals(200, update(viewerId, "EDITOR", false).getStatus());
        assertEquals(401, call(HttpMethod.GET, "/api/articles", promoted, null).getStatus());
        assertEquals(401, login(viewerName, PASSWORD).getStatus());
    }

    @Test
    void adminCannotLockOrDemoteSelf() throws Exception {
        long adminId = users.findByUsername("admin").orElseThrow().getId();
        assertEquals(409, update(adminId, "VIEWER", true).getStatus());
        assertEquals(409, update(adminId, "ADMIN", false).getStatus());
        assertEquals(200, call(HttpMethod.GET, "/api/users", admin, null).getStatus());
    }

    @Test
    void changingPasswordInvalidatesOldTokenAndReturnsNewOne() throws Exception {
        assertEquals(400, call(HttpMethod.POST, "/api/auth/password", viewer,
                Map.of("currentPassword", "sai", "newPassword", "mat-khau-moi")).getStatus());
        assertEquals(400, call(HttpMethod.POST, "/api/auth/password", viewer,
                Map.of("currentPassword", PASSWORD, "newPassword", "ngan")).getStatus());

        MockHttpServletResponse changed = call(HttpMethod.POST, "/api/auth/password", viewer,
                Map.of("currentPassword", PASSWORD, "newPassword", "mat-khau-moi"));

        assertEquals(200, changed.getStatus());
        assertEquals(401, call(HttpMethod.GET, "/api/articles", viewer, null).getStatus());
        assertEquals(200, call(HttpMethod.GET, "/api/articles",
                json(changed).get("token").asText(), null).getStatus());
        assertEquals(401, login(viewerName, PASSWORD).getStatus());
    }

    @Test
    void passwordsAreHashedAndNeverReturned() throws Exception {
        assertTrue(users.findByUsername(viewerName).orElseThrow().getPasswordHash().startsWith("$2"));
        String body = call(HttpMethod.GET, "/api/users", admin, null)
                .getContentAsString(StandardCharsets.UTF_8);
        assertTrue(body.contains(viewerName));
        assertFalse(body.toLowerCase().contains("password"));
        assertFalse(body.contains("$2"));
    }

    @Test
    void usernamesAreCaseInsensitiveAndValidated() throws Exception {
        assertEquals(200, login(" " + viewerName.toUpperCase() + " ", PASSWORD).getStatus());
        assertEquals(409, create(viewerName.toUpperCase(), PASSWORD).getStatus());
        assertEquals(409, create("system", PASSWORD).getStatus());
        assertEquals(400, create("có dấu", PASSWORD).getStatus());
        assertEquals(400, create("hop-le", "ngan").getStatus());
    }

    @Test
    void auditLogRecordsWhoDidWhat() throws Exception {
        long id = createArticle("PUBLISHED");
        call(HttpMethod.DELETE, "/api/articles/" + id, editor, null);
        call(HttpMethod.DELETE, "/api/articles/" + id, viewer, null);
        login(viewerName, "sai-mat-khau");
        login("mat-khau-go-nham", "x");

        JsonNode log = json(call(HttpMethod.GET, "/api/audit-logs?size=100", admin, null)).get("items");

        List<String> actions = log.findValuesAsText("targetId").isEmpty() ? List.of()
                : java.util.stream.StreamSupport.stream(log.spliterator(), false)
                .filter(row -> row.get("targetId").asLong() == id
                        && "ARTICLE".equals(row.get("targetType").asText()))
                .map(row -> row.get("action").asText()).toList();
        assertEquals(List.of("ARTICLE_TRASHED", "ARTICLE_PUBLISHED", "ARTICLE_CREATED"), actions);
        assertNotEquals("system", log.get(2).get("username").asText());
        assertEquals("LOGIN_FAILED", log.get(1).get("action").asText());
        assertEquals(viewerName, log.get(1).get("username").asText());
        assertEquals("(không rõ)", log.get(0).get("username").asText());
        assertFalse(log.toString().contains("go-nham"));

        JsonNode mine = json(call(HttpMethod.GET,
                "/api/audit-logs?username=" + viewerName, admin, null)).get("items");
        assertEquals(2, mine.size());
    }

    private String newUser(Role role) {
        String name = "u" + UUID.randomUUID().toString().substring(0, 12);
        service.create(name, PASSWORD, role);
        return name;
    }

    private long createArticle(String status) throws Exception {
        MockHttpServletResponse created =
                call(HttpMethod.POST, "/api/articles", editor, article("Tin", status));
        assertEquals(201, created.getStatus());
        return json(created).get("id").asLong();
    }

    private Map<String, Object> article(String title, String status) {
        return Map.of("title", title, "content", "x", "categoryId", 1, "authorId", 1,
                "version", 0, "status", status == null ? "DRAFT" : status);
    }

    private MockHttpServletResponse create(String username, String password) throws Exception {
        return call(HttpMethod.POST, "/api/users", admin,
                Map.of("username", username, "password", password, "role", "VIEWER"));
    }

    private MockHttpServletResponse update(long id, String role, boolean enabled) throws Exception {
        return call(HttpMethod.PUT, "/api/users/" + id, admin,
                Map.of("role", role, "enabled", enabled));
    }

    private MockHttpServletResponse login(String username, String password) throws Exception {
        return call(HttpMethod.POST, "/api/auth/login", null,
                Map.of("username", username, "password", password));
    }

    private String token(String username, String password) throws Exception {
        return json(login(username, password)).get("token").asText();
    }

    private MockHttpServletResponse call(HttpMethod method, String path, String token, Object body)
            throws Exception {
        MockHttpServletRequestBuilder request = request(method, path);
        if (token != null) {
            request.header("Authorization", "Bearer " + token);
        }
        if (body != null) {
            request.contentType(MediaType.APPLICATION_JSON).content(mapper.writeValueAsBytes(body));
        }
        return mvc.perform(request).andReturn().getResponse();
    }

    private JsonNode json(MockHttpServletResponse response) throws Exception {
        return mapper.readTree(response.getContentAsString(StandardCharsets.UTF_8));
    }
}
