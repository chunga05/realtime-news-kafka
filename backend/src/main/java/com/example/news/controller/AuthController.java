package com.example.news.controller;

import com.example.news.dto.LoginResponse;
import com.example.news.security.CurrentUser;
import com.example.news.service.UserService;
import org.springframework.security.core.annotation.AuthenticationPrincipal;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

@RestController
@RequestMapping("/api/auth")
public class AuthController {

    public record LoginRequest(String username, String password) {
    }

    public record ChangePasswordRequest(String currentPassword, String newPassword) {
    }

    private final UserService service;

    public AuthController(UserService service) {
        this.service = service;
    }

    @PostMapping("/login")
    public LoginResponse login(@RequestBody LoginRequest req) {
        return service.login(req.username(), req.password());
    }

    @PostMapping("/password")
    public LoginResponse changePassword(@AuthenticationPrincipal CurrentUser user,
                                        @RequestBody ChangePasswordRequest req) {
        return service.changePassword(user.id(), req.currentPassword(), req.newPassword());
    }
}
