package com.banca.tecnica.solicitudes.infrastructure.config;

import com.banca.tecnica.solicitudes.infrastructure.web.CorrelationIdFilter;
import com.banca.tecnica.solicitudes.infrastructure.web.dto.ErrorRespuesta;
import com.fasterxml.jackson.databind.ObjectMapper;
import jakarta.servlet.http.HttpServletResponse;
import org.slf4j.MDC;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.boot.web.servlet.FilterRegistrationBean;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;
import org.springframework.http.HttpStatus;
import org.springframework.http.MediaType;
import org.springframework.security.access.AccessDeniedException;
import org.springframework.security.authorization.AuthorizationDeniedException;
import org.springframework.security.config.annotation.method.configuration.EnableMethodSecurity;
import org.springframework.security.config.annotation.web.builders.HttpSecurity;
import org.springframework.security.config.annotation.web.configurers.AbstractHttpConfigurer;
import org.springframework.security.config.http.SessionCreationPolicy;
import org.springframework.security.oauth2.jose.jws.MacAlgorithm;
import org.springframework.security.oauth2.jwt.JwtDecoder;
import org.springframework.security.oauth2.jwt.JwtValidators;
import org.springframework.security.oauth2.jwt.NimbusJwtDecoder;
import org.springframework.security.web.SecurityFilterChain;
import org.springframework.security.web.authentication.UsernamePasswordAuthenticationFilter;

import javax.crypto.SecretKey;
import javax.crypto.spec.SecretKeySpec;
import java.io.IOException;
import java.nio.charset.StandardCharsets;

/**
 * Seguridad del servicio (§3.3, PA-06), igual que la de ms-productos: cadena sin sesión y
 * sin CSRF (es una API con token), rutas públicas solo las de Swagger, health e info,
 * autenticación obligatoria en el resto y {@code @EnableMethodSecurity} para que actúen los
 * {@code @PreAuthorize} del controlador.
 *
 * <p>El 401 y el 403 salen con el mismo {@link ErrorRespuesta} de tres campos que el resto de
 * errores: {@code NO_AUTENTICADO} y {@code SIN_PERMISO} (§3.2). Un {@code @PreAuthorize} que
 * falla trae un mensaje en inglés de la librería y se responde con el texto genérico; una
 * denegación lanzada por el servicio (un CLIENTE pidiendo una solicitud ajena) trae su propio
 * mensaje en español y se respeta.</p>
 */
@Configuration
@EnableMethodSecurity
public class SeguridadConfig {

    /** Rutas que no piden token (§3.3): Swagger, health e info. */
    public static final String[] RUTAS_PUBLICAS = {
            "/swagger-ui.html", "/swagger-ui/**", "/v3/api-docs/**",
            "/actuator/health", "/actuator/health/**", "/actuator/info"
    };

    private static final String MENSAJE_SIN_PERMISO = "El rol del token no alcanza para esta operación.";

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
    public SecurityFilterChain securityFilterChain(HttpSecurity http, JwtAuthenticationFilter filtroJwt,
                                                   ObjectMapper json) throws Exception {
        http
                .csrf(AbstractHttpConfigurer::disable)
                .sessionManagement(sesion -> sesion.sessionCreationPolicy(SessionCreationPolicy.STATELESS))
                .authorizeHttpRequests(auth -> auth
                        .requestMatchers(RUTAS_PUBLICAS).permitAll()
                        .anyRequest().authenticated())
                .addFilterBefore(filtroJwt, UsernamePasswordAuthenticationFilter.class)
                .exceptionHandling(manejo -> manejo
                        .authenticationEntryPoint((peticion, respuesta, ex) -> escribir(respuesta, json,
                                HttpStatus.UNAUTHORIZED, "NO_AUTENTICADO",
                                "El token es obligatorio o no es válido."))
                        .accessDeniedHandler((peticion, respuesta, ex) -> escribir(respuesta, json,
                                HttpStatus.FORBIDDEN, "SIN_PERMISO", mensajeDeDenegacion(ex))));
        return http.build();
    }

    /**
     * El filtro JWT va dentro de la cadena de seguridad, no como filtro de servlet suelto:
     * se desactiva su registro automático para que no se ejecute dos veces.
     */
    @Bean
    public FilterRegistrationBean<JwtAuthenticationFilter> registroFiltroJwt(JwtAuthenticationFilter filtro) {
        FilterRegistrationBean<JwtAuthenticationFilter> registro = new FilterRegistrationBean<>(filtro);
        registro.setEnabled(false);
        return registro;
    }

    /** Un fallo de rol ({@code @PreAuthorize}) lleva texto genérico; el resto conserva su mensaje. */
    static String mensajeDeDenegacion(AccessDeniedException ex) {
        if (ex instanceof AuthorizationDeniedException || ex.getMessage() == null || ex.getMessage().isBlank()) {
            return MENSAJE_SIN_PERMISO;
        }
        return ex.getMessage();
    }

    private static void escribir(HttpServletResponse respuesta, ObjectMapper json, HttpStatus estado,
                                 String codigo, String mensaje) throws IOException {
        respuesta.setStatus(estado.value());
        respuesta.setContentType(MediaType.APPLICATION_JSON_VALUE);
        respuesta.setCharacterEncoding(StandardCharsets.UTF_8.name());
        json.writeValue(respuesta.getWriter(),
                new ErrorRespuesta(codigo, mensaje, MDC.get(CorrelationIdFilter.MDC_KEY)));
    }
}
