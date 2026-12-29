package com.banca.tecnica.solicitudes.infrastructure.config;

import jakarta.servlet.FilterChain;
import jakarta.servlet.ServletException;
import jakarta.servlet.http.HttpServletRequest;
import jakarta.servlet.http.HttpServletResponse;
import org.springframework.http.HttpHeaders;
import org.springframework.security.core.GrantedAuthority;
import org.springframework.security.core.authority.SimpleGrantedAuthority;
import org.springframework.security.core.context.SecurityContextHolder;
import org.springframework.security.oauth2.jwt.Jwt;
import org.springframework.security.oauth2.jwt.JwtDecoder;
import org.springframework.security.oauth2.jwt.JwtException;
import org.springframework.security.oauth2.server.resource.authentication.JwtAuthenticationToken;
import org.springframework.stereotype.Component;
import org.springframework.web.filter.OncePerRequestFilter;

import java.io.IOException;
import java.util.List;
import java.util.Optional;

/**
 * Valida el token en el servicio (§3.3, PA-06), igual que en ms-productos. Lee
 * {@code Authorization: Bearer ...}, decodifica con el {@link JwtDecoder} HS256 (firma,
 * vigencia y emisor) y, si es válido, deja la autenticación en el contexto con las
 * autoridades {@code ROLE_*} que salen de la claim {@code roles}
 * ({@link RolUsuario#autoridad()}). El nombre del principal es el {@code sub} del token: el
 * documento del cliente en las solicitudes, el usuario del asesor en la aprobación.
 *
 * <p>Si no hay token o no es válido no escribe la respuesta: sigue sin autenticación y el
 * {@code AuthenticationEntryPoint} de {@code SeguridadConfig} responde 401 NO_AUTENTICADO.</p>
 */
@Component
public class JwtAuthenticationFilter extends OncePerRequestFilter {

    private static final String PREFIJO = "Bearer ";
    private static final String CLAIM_ROLES = "roles";

    private final JwtDecoder jwtDecoder;

    public JwtAuthenticationFilter(JwtDecoder jwtDecoder) {
        this.jwtDecoder = jwtDecoder;
    }

    @Override
    protected void doFilterInternal(HttpServletRequest peticion, HttpServletResponse respuesta, FilterChain cadena)
            throws ServletException, IOException {
        String cabecera = peticion.getHeader(HttpHeaders.AUTHORIZATION);
        if (cabecera != null && cabecera.startsWith(PREFIJO)
                && SecurityContextHolder.getContext().getAuthentication() == null) {
            try {
                Jwt jwt = jwtDecoder.decode(cabecera.substring(PREFIJO.length()));
                SecurityContextHolder.getContext().setAuthentication(
                        new JwtAuthenticationToken(jwt, autoridades(jwt), jwt.getSubject()));
            } catch (JwtException ex) {
                SecurityContextHolder.clearContext();
            }
        }
        cadena.doFilter(peticion, respuesta);
    }

    /** Convierte la claim {@code roles} en autoridades {@code ROLE_*}; lo que no sea un rol conocido se ignora. */
    static List<GrantedAuthority> autoridades(Jwt jwt) {
        List<String> roles = jwt.getClaimAsStringList(CLAIM_ROLES);
        if (roles == null) {
            return List.of();
        }
        return roles.stream()
                .map(RolUsuario::de)
                .flatMap(Optional::stream)
                .<GrantedAuthority>map(rol -> new SimpleGrantedAuthority(rol.autoridad()))
                .toList();
    }
}
