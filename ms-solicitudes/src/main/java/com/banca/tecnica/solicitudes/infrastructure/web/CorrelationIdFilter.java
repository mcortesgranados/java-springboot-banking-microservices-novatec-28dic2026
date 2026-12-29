package com.banca.tecnica.solicitudes.infrastructure.web;

import jakarta.servlet.FilterChain;
import jakarta.servlet.ServletException;
import jakarta.servlet.http.HttpServletRequest;
import jakarta.servlet.http.HttpServletResponse;
import org.slf4j.MDC;
import org.springframework.core.Ordered;
import org.springframework.core.annotation.Order;
import org.springframework.stereotype.Component;
import org.springframework.web.filter.OncePerRequestFilter;

import java.io.IOException;
import java.util.UUID;

/**
 * Filtro de correlación (§3.4, PA-07), igual que el de ms-productos. Lee
 * {@code X-Correlation-Id}; si no viene, genera un UUID; lo guarda en el MDC con la clave
 * {@code correlationId}, lo devuelve en la cabecera de la respuesta y lo limpia en el
 * {@code finally} para que no se herede entre hilos del pool. Va antes que la seguridad para
 * que incluso un 401 lleve el identificador.
 */
@Component
@Order(Ordered.HIGHEST_PRECEDENCE)
public class CorrelationIdFilter extends OncePerRequestFilter {

    /** Cabecera publicada en el diagrama de clases 5. */
    public static final String HEADER = "X-Correlation-Id";
    /** Clave del MDC; el patrón de log la imprime con %X{correlationId}. */
    public static final String MDC_KEY = "correlationId";

    @Override
    protected void doFilterInternal(HttpServletRequest peticion, HttpServletResponse respuesta, FilterChain cadena)
            throws ServletException, IOException {
        String correlationId = peticion.getHeader(HEADER);
        if (correlationId == null || correlationId.isBlank()) {
            correlationId = UUID.randomUUID().toString();
        }
        MDC.put(MDC_KEY, correlationId);
        respuesta.setHeader(HEADER, correlationId);
        try {
            cadena.doFilter(peticion, respuesta);
        } finally {
            MDC.remove(MDC_KEY);
        }
    }
}
