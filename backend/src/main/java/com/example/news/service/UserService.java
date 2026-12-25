package com.example.news.service;

import com.example.news.dto.LoginResponse;
import com.example.news.dto.UserResponse;
import com.example.news.exception.ConflictException;
import com.example.news.exception.NotFoundException;
import com.example.news.exception.UnauthorizedException;
import com.example.news.model.AppUser;
import com.example.news.model.AuditAction;
import com.example.news.model.Role;
import com.example.news.repository.AppUserRepository;
import com.example.news.security.SessionsRevoked;
import com.example.news.security.TokenService;
import org.springframework.context.ApplicationEventPublisher;
import org.springframework.security.crypto.password.PasswordEncoder;
import org.springframework.security.oauth2.jwt.Jwt;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.nio.charset.StandardCharsets;
import java.util.List;
import java.util.Locale;

/** Đăng nhập và quản lý tài khoản. */
@Service
public class UserService {

    public static final String USERNAME_TAKEN = "Tên đăng nhập đã tồn tại.";

    private static final String TARGET = "USER";

    private final AppUserRepository users;
    private final PasswordEncoder passwords;
    private final TokenService tokens;
    private final AuditService audit;
    private final ApplicationEventPublisher events;
    /** So mật khẩu với giá trị này khi tài khoản không tồn tại, để thời gian trả lời như nhau. */
    private final String dummyHash;

    public UserService(AppUserRepository users, PasswordEncoder passwords, TokenService tokens,
                       AuditService audit, ApplicationEventPublisher events) {
        this.users = users;
        this.passwords = passwords;
        this.tokens = tokens;
        this.audit = audit;
        this.events = events;
        this.dummyHash = passwords.encode("no-such-user");
    }

    /** Không @Transactional: nhật ký đăng nhập sai phải được lưu dù yêu cầu bị từ chối. */
    public LoginResponse login(String username, String password) {
        AppUser user = users.findByUsername(normalize(username)).orElse(null);
        boolean matches = matches(password, user == null ? dummyHash : user.getPasswordHash());
        if (user == null || !matches) {
            // Không ghi tên lạ: người dùng đôi khi gõ nhầm mật khẩu vào ô tên đăng nhập.
            audit.recordAs(user == null ? "(không rõ)" : user.getUsername(),
                    AuditAction.LOGIN_FAILED, null, null, null);
            throw new UnauthorizedException("Tên đăng nhập hoặc mật khẩu không đúng.");
        }
        if (!user.isEnabled()) {
            audit.recordAs(user.getUsername(), AuditAction.LOGIN_FAILED, null, null,
                    "Tài khoản đang bị khóa");
            throw new UnauthorizedException("Tài khoản đã bị khóa. Hãy liên hệ quản trị viên.");
        }
        audit.recordAs(user.getUsername(), AuditAction.LOGIN, null, null, null);
        return session(user);
    }

    /** Đổi mật khẩu của chính mình: các phiên khác bị đăng xuất, phiên này nhận token mới. */
    @Transactional
    public LoginResponse changePassword(Long id, String currentPassword, String newPassword) {
        AppUser user = find(id);
        if (!matches(currentPassword, user.getPasswordHash())) {
            throw new IllegalArgumentException("Mật khẩu hiện tại không đúng.");
        }
        setPassword(user, newPassword);
        audit.record(AuditAction.PASSWORD_CHANGED, TARGET, id, user.getUsername());
        return session(user);
    }

    @Transactional(readOnly = true)
    public List<UserResponse> list() {
        return users.findAllByOrderByUsername().stream().map(UserResponse::from).toList();
    }

    @Transactional
    public UserResponse create(String username, String password, Role role) {
        String name = normalize(username);
        if (!name.matches("[a-z0-9._-]{3,50}")) {
            throw new IllegalArgumentException("Tên đăng nhập dài 3-50 ký tự, chỉ gồm chữ không "
                    + "dấu, số và các dấu . _ -");
        }
        if (name.equals(AuditService.SYSTEM) || users.existsByUsername(name)) {
            throw new ConflictException(USERNAME_TAKEN);
        }
        AppUser user = users.save(new AppUser(name, encode(password), role));
        audit.record(AuditAction.USER_CREATED, TARGET, user.getId(), name + " - " + role);
        return UserResponse.from(user);
    }

    /** Đổi vai trò hoặc khóa/mở khóa; người bị ảnh hưởng phải đăng nhập lại. */
    @Transactional
    public UserResponse update(Long id, Role role, boolean enabled, Long actorId) {
        AppUser user = find(id);
        if (user.getRole() == role && user.isEnabled() == enabled) {
            return UserResponse.from(user);
        }
        if (id.equals(actorId)) {
            // Nhờ vậy luôn còn ít nhất một ADMIN hoạt động.
            throw new ConflictException("Không thể tự đổi vai trò hoặc tự khóa tài khoản của mình.");
        }
        user.setRole(role);
        user.setEnabled(enabled);
        revokeSessions(user);
        audit.record(AuditAction.USER_UPDATED, TARGET, id,
                user.getUsername() + " - " + role + (enabled ? "" : " - đã khóa"));
        return UserResponse.from(user);
    }

    @Transactional
    public void resetPassword(Long id, String newPassword) {
        AppUser user = find(id);
        setPassword(user, newPassword);
        audit.record(AuditAction.USER_PASSWORD_RESET, TARGET, id, user.getUsername());
    }

    private void setPassword(AppUser user, String password) {
        user.setPasswordHash(encode(password));
        revokeSessions(user);
    }

    private void revokeSessions(AppUser user) {
        user.revokeTokens();
        events.publishEvent(new SessionsRevoked(user.getId()));
    }

    private LoginResponse session(AppUser user) {
        Jwt token = tokens.issue(user);
        return new LoginResponse(token.getTokenValue(), token.getExpiresAt(),
                UserResponse.from(user));
    }

    private boolean matches(String password, String hash) {
        return password != null && passwords.matches(password, hash);
    }

    private String encode(String password) {
        // BCrypt chỉ dùng 72 byte đầu, nên không nhận mật khẩu dài hơn.
        if (password == null || password.length() < 8
                || password.getBytes(StandardCharsets.UTF_8).length > 72) {
            throw new IllegalArgumentException("Mật khẩu phải có ít nhất 8 ký tự và không quá 72 byte.");
        }
        return passwords.encode(password);
    }

    private AppUser find(Long id) {
        return users.findById(id).orElseThrow(() -> new NotFoundException("Tài khoản", id));
    }

    private static String normalize(String username) {
        return username == null ? "" : username.trim().toLowerCase(Locale.ROOT);
    }
}
