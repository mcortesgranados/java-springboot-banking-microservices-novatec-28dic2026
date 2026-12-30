package com.banca.tecnica.gateway.web;

import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.slf4j.MDC;
import org.springframework.cloud.gateway.filter.GatewayFilterChain;
import org.springframework.cloud.gateway.filter.GlobalFilter;
import org.springframework.core.Ordered;
import org.springframework.http.server.reactive.ServerHttpRequest;
import org.springframework.stereotype.Component;
import org.springframework.web.server.ServerWebExchange;
import reactor.core.publisher.Mono;

import java.util.UUID;

/**
 * Correlación en el gateway (F10-T3, PA-07, §3.4), hermano reactivo del
 * {@code CorrelationIdFilter} de los servicios. Corre antes que {@code JwtGlobalFilter}
 * (orden {@code -200} frente a {@code -100}) para que incluso un 401 o un 403 lleven
 * identificador:
 * <ol>
 *   <li>Lee {@code X-Correlation-Id} de la petición; si no viene o viene en blanco, genera un
 *       UUID.</li>
 *   <li>Lo guarda en el MDC con la clave {@code correlationId}, que es la que imprime el
 *       patrón de log del {@code application.yml}.</li>
 *   <li>Reescribe la cabecera de la petición con el valor resuelto, de modo que el servicio
 *       de destino la reciba tal cual y la encuentre en su MDC.</li>
 *   <li>La pone en la cabecera de la respuesta para devolver el mismo valor que entró.</li>
 * </ol>
 *
 * <p>El MDC es de hilo: en un gateway reactivo solo cubre lo que se escribe en el hilo del
 * event loop mientras dura el filtro, y se limpia al terminar la cadena. Las líneas de log
 * de los servicios comparten el identificador porque lo reciben por cabecera, no por el
 * MDC del gateway.</p>
 */
@Component
public class CorrelationIdGlobalFilter implements GlobalFilter, Ordered {

    /** Cabecera publicada (la misma constante que {@code CorrelationIdFilter} en los servicios). */
    public static final String HEADER = "X-Correlation-Id";
    /** Clave del MDC; el patrón de log la imprime con {@code %X{correlationId}}. */
    public static final String MDC_KEY = "correlationId";
    /** Antes que JwtGlobalFilter (-100). */
    public static final int ORDEN = -200;

    private static final Logger log = LoggerFactory.getLogger(CorrelationIdGlobalFilter.class);

    @Override
    public Mono<Void> filter(ServerWebExchange exchange, GatewayFilterChain chain) {
        String entrante = exchange.getRequest().getHeaders().getFirst(HEADER);
        String correlationId = (entrante == null || entrante.isBlank())
                ? UUID.randomUUID().toString()
                : entrante;
        ServerHttpRequest peticion = exchange.getRequest().mutate()
                .headers(cabeceras -> cabeceras.set(HEADER, correlationId))
                .build();
        ServerWebExchange conCorrelacion = exchange.mutate().request(peticion).build();
        // La cabecera se fija justo antes de confirmar la respuesta (no al entrar): el servicio de
        // destino ya puso la suya con el mismo valor y reenviarla deja dos cabeceras iguales; un
        // set en el ultimo momento deja una sola, y tambien cubre los 401/403 que escribe el
        // JwtGlobalFilter sin pasar por ningun servicio.
        conCorrelacion.getResponse().beforeCommit(() -> {
            conCorrelacion.getResponse().getHeaders().set(HEADER, correlationId);
            return Mono.empty();
        });
        MDC.put(MDC_KEY, correlationId);
        log.info("Peticion {} {} con correlacion {}", peticion.getMethod().name(),
                peticion.getPath().value(), correlationId);
        return chain.filter(conCorrelacion)
                .doFinally(ignorado -> MDC.remove(MDC_KEY));
    }

    @Override
    public int getOrder() {
        return ORDEN;
    }
}
