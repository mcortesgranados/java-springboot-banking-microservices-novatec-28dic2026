package com.banca.tecnica.gateway.security;

import com.banca.tecnica.gateway.web.CorrelationIdGlobalFilter;
import com.banca.tecnica.gateway.web.ErrorRespuesta;
import com.fasterxml.jackson.core.JsonProcessingException;
import com.fasterxml.jackson.databind.ObjectMapper;
import org.springframework.cloud.gateway.filter.GatewayFilterChain;
import org.springframework.cloud.gateway.filter.GlobalFilter;
import org.springframework.core.Ordered;
import org.springframework.core.io.buffer.DataBuffer;
import org.springframework.http.HttpHeaders;
import org.springframework.http.HttpMethod;
import org.springframework.http.HttpStatus;
import org.springframework.http.MediaType;
import org.springframework.http.server.reactive.ServerHttpRequest;
import org.springframework.http.server.reactive.ServerHttpResponse;
import org.springframework.security.oauth2.jwt.Jwt;
import org.springframework.security.oauth2.jwt.JwtDecoder;
import org.springframework.security.oauth2.jwt.JwtException;
import org.springframework.stereotype.Component;
import org.springframework.web.server.ServerWebExchange;
import reactor.core.publisher.Mono;

import java.nio.charset.StandardCharsets;
import java.util.EnumSet;
import java.util.List;
import java.util.Optional;
import java.util.Set;
import java.util.stream.Collectors;

/**
 * Filtro global de JWT del gateway (F10-T2, PA-06, §3.3). Corre antes de que la peticion
 * salga hacia el servicio:
 * <ol>
 *   <li>Las rutas publicas (salud, informacion y Swagger) pasan sin token.</li>
 *   <li>Se lee {@code Authorization: Bearer ...} y se decodifica con el {@link JwtDecoder}
 *       HS256: firma, vigencia y emisor. Si falta o no vale, 401 {@code NO_AUTENTICADO}.</li>
 *   <li>Con el token valido se aplica la matriz de roles de §5 por prefijo y metodo; si
 *       ningun rol del token alcanza, 403 {@code SIN_PERMISO}.</li>
 * </ol>
 *
 * <p>Los dos rechazos salen con el mismo {@link ErrorRespuesta} de tres campos que los
 * servicios (§3.2). El gateway no sustituye la seguridad de los servicios: el token viaja
 * tal cual y cada servicio lo vuelve a validar (seguridad en dos capas, §3.3).</p>
 */
@Component
public class JwtGlobalFilter implements GlobalFilter, Ordered {

    /** Antes de los filtros de enrutado (RouteToRequestUrlFilter, 10000) y de escritura (-1). */
    public static final int ORDEN = -100;

    static final String MENSAJE_NO_AUTENTICADO = "El token es obligatorio o no es válido.";
    static final String MENSAJE_SIN_PERMISO = "El rol del token no alcanza para esta operación.";

    private static final String PREFIJO = "Bearer ";
    private static final String CLAIM_ROLES = "roles";
    private static final String BASE_PRODUCTOS = "/api/productos";
    private static final String BASE_SOLICITUDES = "/api/solicitudes";

    private final JwtDecoder jwtDecoder;
    private final ObjectMapper objectMapper;

    public JwtGlobalFilter(JwtDecoder jwtDecoder, ObjectMapper objectMapper) {
        this.jwtDecoder = jwtDecoder;
        this.objectMapper = objectMapper;
    }

    @Override
    public Mono<Void> filter(ServerWebExchange exchange, GatewayFilterChain chain) {
        ServerHttpRequest peticion = exchange.getRequest();
        String ruta = peticion.getPath().value();
        if (esPublica(ruta)) {
            return chain.filter(exchange);
        }
        String autorizacion = peticion.getHeaders().getFirst(HttpHeaders.AUTHORIZATION);
        if (autorizacion == null || !autorizacion.startsWith(PREFIJO)
                || autorizacion.length() == PREFIJO.length()) {
            return rechazar(exchange, HttpStatus.UNAUTHORIZED, "NO_AUTENTICADO", MENSAJE_NO_AUTENTICADO);
        }
        Jwt jwt;
        try {
            jwt = jwtDecoder.decode(autorizacion.substring(PREFIJO.length()));
        } catch (JwtException | IllegalArgumentException ex) {
            return rechazar(exchange, HttpStatus.UNAUTHORIZED, "NO_AUTENTICADO", MENSAJE_NO_AUTENTICADO);
        }
        Set<RolUsuario> roles = rolesDe(jwt);
        Set<RolUsuario> exigidos = rolesPermitidos(peticion.getMethod(), ruta);
        if (exigidos.isEmpty() || roles.stream().noneMatch(exigidos::contains)) {
            return rechazar(exchange, HttpStatus.FORBIDDEN, "SIN_PERMISO", MENSAJE_SIN_PERMISO);
        }
        return chain.filter(exchange);
    }

    @Override
    public int getOrder() {
        return ORDEN;
    }

    /** Rutas que no piden token (§3.3): salud, informacion, documentacion y docs agregados. */
    static boolean esPublica(String ruta) {
        return ruta.equals("/actuator/health") || ruta.startsWith("/actuator/health/")
                || ruta.equals("/actuator/info")
                || ruta.equals("/swagger-ui.html") || ruta.startsWith("/swagger-ui/")
                || ruta.equals("/v3/api-docs") || ruta.startsWith("/v3/api-docs/")
                || ruta.equals("/docs") || ruta.startsWith("/docs/");
    }

    /** Roles del token; lo que no sea un rol conocido se ignora. */
    static Set<RolUsuario> rolesDe(Jwt jwt) {
        List<String> nombres = jwt.getClaimAsStringList(CLAIM_ROLES);
        if (nombres == null) {
            return Set.of();
        }
        return nombres.stream()
                .map(RolUsuario::de)
                .flatMap(Optional::stream)
                .collect(Collectors.toSet());
    }

    /**
     * Matriz de roles de §5: que roles pueden llamar a una ruta con un metodo. Conjunto
     * vacio quiere decir que la combinacion no esta en la matriz y se rechaza.
     */
    static Set<RolUsuario> rolesPermitidos(HttpMethod metodo, String ruta) {
        String normalizada = normalizar(ruta);
        if (normalizada.equals(BASE_PRODUCTOS) || normalizada.startsWith(BASE_PRODUCTOS + "/")) {
            return rolesDeProductos(metodo, resto(normalizada, BASE_PRODUCTOS));
        }
        if (normalizada.equals(BASE_SOLICITUDES) || normalizada.startsWith(BASE_SOLICITUDES + "/")) {
            return rolesDeSolicitudes(metodo, resto(normalizada, BASE_SOLICITUDES));
        }
        return Set.of();
    }

    private static Set<RolUsuario> rolesDeProductos(HttpMethod metodo, String resto) {
        boolean unSegmento = !resto.isEmpty() && !resto.contains("/");
        if (metodo == HttpMethod.POST && resto.isEmpty()) {
            return EnumSet.of(RolUsuario.ADMINISTRADOR);
        }
        if (metodo == HttpMethod.GET) {
            if (resto.isEmpty()) {
                return EnumSet.of(RolUsuario.ADMINISTRADOR, RolUsuario.CLIENTE);
            }
            if (unSegmento) {
                return EnumSet.allOf(RolUsuario.class);
            }
        }
        if ((metodo == HttpMethod.PUT || metodo == HttpMethod.DELETE) && unSegmento) {
            return EnumSet.of(RolUsuario.ADMINISTRADOR);
        }
        return Set.of();
    }

    private static Set<RolUsuario> rolesDeSolicitudes(HttpMethod metodo, String resto) {
        String[] partes = resto.isEmpty() ? new String[0] : resto.split("/");
        if (metodo == HttpMethod.POST) {
            if (partes.length == 0) {
                return EnumSet.of(RolUsuario.CLIENTE);
            }
            if (partes.length == 2 && partes[1].equals("aprobacion")) {
                return EnumSet.of(RolUsuario.ASESOR);
            }
        }
        if (metodo == HttpMethod.GET && partes.length <= 1) {
            return EnumSet.of(RolUsuario.ASESOR, RolUsuario.CLIENTE);
        }
        return Set.of();
    }

    private static String normalizar(String ruta) {
        String resultado = ruta;
        while (resultado.length() > 1 && resultado.endsWith("/")) {
            resultado = resultado.substring(0, resultado.length() - 1);
        }
        return resultado;
    }

    private static String resto(String rutaNormalizada, String base) {
        return rutaNormalizada.length() > base.length() ? rutaNormalizada.substring(base.length() + 1) : "";
    }

    private Mono<Void> rechazar(ServerWebExchange exchange, HttpStatus estado, String codigo, String mensaje) {
        ServerHttpResponse respuesta = exchange.getResponse();
        respuesta.setStatusCode(estado);
        respuesta.getHeaders().setContentType(MediaType.APPLICATION_JSON);
        // CorrelationIdGlobalFilter (orden -200) ya reescribio la cabecera con el valor resuelto.
        String correlacion = exchange.getRequest().getHeaders().getFirst(CorrelationIdGlobalFilter.HEADER);
        byte[] cuerpo;
        try {
            cuerpo = objectMapper.writeValueAsBytes(new ErrorRespuesta(codigo, mensaje, correlacion));
        } catch (JsonProcessingException ex) {
            cuerpo = ("{\"codigo\":\"" + codigo + "\",\"mensaje\":\"" + mensaje + "\"}")
                    .getBytes(StandardCharsets.UTF_8);
        }
        DataBuffer buffer = respuesta.bufferFactory().wrap(cuerpo);
        return respuesta.writeWith(Mono.just(buffer));
    }
}
