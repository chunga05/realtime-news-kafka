package com.example.news.security;

import com.example.news.model.AppUser;
import com.example.news.repository.AppUserRepository;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.core.convert.converter.Converter;
import org.springframework.security.authentication.AbstractAuthenticationToken;
import org.springframework.security.authentication.UsernamePasswordAuthenticationToken;
import org.springframework.security.core.authority.SimpleGrantedAuthority;
import org.springframework.security.oauth2.jose.jws.MacAlgorithm;
import org.springframework.security.oauth2.jwt.Jwt;
import org.springframework.security.oauth2.jwt.JwtClaimsSet;
import org.springframework.security.oauth2.jwt.JwtEncoder;
import org.springframework.security.oauth2.jwt.JwtEncoderParameters;
import org.springframework.security.oauth2.jwt.JwsHeader;
import org.springframework.security.oauth2.server.resource.InvalidBearerTokenException;
import org.springframework.stereotype.Component;

import java.time.Duration;
import java.time.Instant;
import java.util.List;

/**
 * Cấp JWT và đổi JWT hợp lệ thành người dùng. Vai trò luôn đọc từ database chứ không
 * từ token, nên khóa tài khoản hoặc đổi quyền có hiệu lực ngay.
 */
@Component
public class TokenService implements Converter<Jwt, AbstractAuthenticationToken> {

    private static final String VERSION_CLAIM = "ver";

    private final JwtEncoder encoder;
    private final AppUserRepository users;
    private final Duration lifetime;

    public TokenService(JwtEncoder encoder, AppUserRepository users,
                        @Value("${app.auth.token-lifetime}") Duration lifetime) {
        this.encoder = encoder;
        this.users = users;
        this.lifetime = lifetime;
    }

    public Jwt issue(AppUser user) {
        Instant now = Instant.now();
        JwtClaimsSet claims = JwtClaimsSet.builder()
                .subject(user.getId().toString())
                .claim(VERSION_CLAIM, user.getTokenVersion())
                .issuedAt(now)
                .expiresAt(now.plus(lifetime))
                .build();
        return encoder.encode(JwtEncoderParameters.from(
                JwsHeader.with(MacAlgorithm.HS256).build(), claims));
    }

    @Override
    public AbstractAuthenticationToken convert(Jwt jwt) {
        Number version = jwt.getClaim(VERSION_CLAIM);
        AppUser user = users.findById(Long.valueOf(jwt.getSubject()))
                .filter(AppUser::isEnabled)
                .filter(u -> version != null && version.intValue() == u.getTokenVersion())
                .orElseThrow(() -> new InvalidBearerTokenException("Token revoked"));
        return UsernamePasswordAuthenticationToken.authenticated(
                new CurrentUser(user.getId(), user.getUsername(), user.getRole(),
                        jwt.getExpiresAt()),
                null,
                List.of(new SimpleGrantedAuthority("ROLE_" + user.getRole())));
    }
}
