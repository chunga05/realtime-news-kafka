package com.example.news.controller;

import com.example.news.dto.UserResponse;
import com.example.news.model.Role;
import com.example.news.security.CurrentUser;
import com.example.news.service.UserService;
import jakarta.validation.Valid;
import jakarta.validation.constraints.NotNull;
import org.springframework.http.HttpStatus;
import org.springframework.security.core.annotation.AuthenticationPrincipal;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.PutMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.ResponseStatus;
import org.springframework.web.bind.annotation.RestController;

import java.util.List;

/** Quản lý tài khoản; chỉ ADMIN gọi được (xem SecurityConfig). */
@RestController
@RequestMapping("/api/users")
public class UserController {

    public record CreateUserRequest(String username, String password,
                                    @NotNull(message = "Thiếu vai trò") Role role) {
    }

    public record UpdateUserRequest(@NotNull(message = "Thiếu vai trò") Role role,
                                    @NotNull(message = "Thiếu trạng thái") Boolean enabled) {
    }

    public record ResetPasswordRequest(String password) {
    }

    private final UserService service;

    public UserController(UserService service) {
        this.service = service;
    }

    @GetMapping
    public List<UserResponse> list() {
        return service.list();
    }

    @PostMapping
    @ResponseStatus(HttpStatus.CREATED)
    public UserResponse create(@Valid @RequestBody CreateUserRequest req) {
        return service.create(req.username(), req.password(), req.role());
    }

    @PutMapping("/{id}")
    public UserResponse update(@PathVariable Long id, @Valid @RequestBody UpdateUserRequest req,
                               @AuthenticationPrincipal CurrentUser actor) {
        return service.update(id, req.role(), req.enabled(), actor.id());
    }

    @PostMapping("/{id}/password")
    @ResponseStatus(HttpStatus.NO_CONTENT)
    public void resetPassword(@PathVariable Long id, @RequestBody ResetPasswordRequest req) {
        service.resetPassword(id, req.password());
    }
}
