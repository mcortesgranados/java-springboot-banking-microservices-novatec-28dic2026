package com.banca.tecnica.gateway.security;

import org.springframework.beans.factory.annotation.Value;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;
import org.springframework.security.config.annotation.web.reactive.EnableWebFluxSecurity;
import org.springframework.security.config.web.server.ServerHttpSecurity;
import org.springframework.security.oauth2.jose.jws.MacAlgorithm;
import org.springframework.security.oauth2.jwt.JwtDecoder;
import org.springframework.security.oauth2.jwt.JwtValidators;
import org.springframework.security.oauth2.jwt.NimbusJwtDecoder;
import org.springframework.security.web.server.SecurityWebFilterChain;

import javax.crypto.SecretKey;
import javax.crypto.spec.SecretKeySpec;
import java.nio.charset.StandardCharsets;

/**
 * Seguridad del gateway (§3.3, PA-06). El {@link JwtDecoder} HS256 es el mismo de los
 * servicios: clave de {@code jwt.secret} y emisor de {@code jwt.issuer}. La cadena reactiva
 * no usa sesion, CSRF, formulario ni httpBasic y deja pasar todo porque quien autentica y
 * decide el rol es {@link JwtGlobalFilter}; sin esta cadena, Spring Boot (con el arranque de
 * recurso OAuth2 en el classpath) pondria la suya por defecto y responderia 401 a todo.
 */
@Configuration
@EnableWebFluxSecurity
public class SeguridadConfig {

    /** Decodificador HS256 con la clave de {@code jwt.secret} y el emisor de {@code jwt.issuer}. */
    @Bean
    public JwtDecoder jwtDecoder(@Value("${jwt.secret}") String secreto, @Value("${jwt.issuer}") String emisor) {
        SecretKey clave = new SecretKeySpec(secreto.getBytes(StandardCharsets.UTF_8), "HmacSHA256");
        NimbusJwtDecoder decodificador = NimbusJwtDecoder.withSecretKey(clave)
                .macAlgorithm(MacAlgorithm.HS256)
                .build();
        decodificador.setJwtValidator(JwtValidators.createDefaultWithIssuer(emisor));
        return decodificador;
    }

    @Bean
    public SecurityWebFilterChain seguridadWeb(ServerHttpSecurity http) {
        return http
                .csrf(ServerHttpSecurity.CsrfSpec::disable)
                .httpBasic(ServerHttpSecurity.HttpBasicSpec::disable)
                .formLogin(ServerHttpSecurity.FormLoginSpec::disable)
                .logout(ServerHttpSecurity.LogoutSpec::disable)
                .authorizeExchange(intercambios -> intercambios.anyExchange().permitAll())
                .build();
    }
}
