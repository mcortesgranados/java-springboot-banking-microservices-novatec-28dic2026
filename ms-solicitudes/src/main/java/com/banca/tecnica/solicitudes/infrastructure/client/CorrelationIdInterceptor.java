package com.banca.tecnica.solicitudes.infrastructure.client;

import jakarta.servlet.http.HttpServletRequest;
import org.slf4j.MDC;
import org.springframework.http.HttpRequest;
import org.springframework.http.client.ClientHttpRequestExecution;
import org.springframework.http.client.ClientHttpRequestInterceptor;
import org.springframework.http.client.ClientHttpResponse;
import org.springframework.stereotype.Component;
import org.springframework.web.context.request.RequestAttributes;
import org.springframework.web.context.request.RequestContextHolder;
import org.springframework.web.context.request.ServletRequestAttributes;

import java.io.IOException;

/**
 * Interceptor de salida de la llamada al catálogo (PA-07, §3.3, §3.4; F7-T4).
 *
 * <p>Copia el {@code correlationId} del MDC a la cabecera {@code X-Correlation-Id} de cada
 * petición saliente y reenvía el {@code Authorization} de la petición que está atendiendo
 * ms-solicitudes tal cual (token relay). Por eso {@code GET /api/productos/{codigo}} admite
 * al ASESOR y al CLIENTE además del ADMINISTRADOR: el catálogo recibe el mismo token y
 * responde con el mismo identificador de correlación.</p>
 *
 * <p>Si no hay {@code correlationId} en el MDC (no debería ocurrir: el filtro de entrada lo
 * pone y el consumidor del evento lo copia del evento) la cabecera no se envía. Si la llamada
 * no viene de una petición HTTP (no hay {@code Authorization} de entrada) tampoco se envía.</p>
 */
@Component
public class CorrelationIdInterceptor implements ClientHttpRequestInterceptor {

    public static final String HEADER = "X-Correlation-Id";
    public static final String CLAVE_MDC = "correlationId";
    private static final String AUTHORIZATION = "Authorization";

    @Override
    public ClientHttpResponse intercept(HttpRequest peticion, byte[] cuerpo,
                                        ClientHttpRequestExecution ejecucion) throws IOException {
        String correlationId = MDC.get(CLAVE_MDC);
        if (correlationId != null && !correlationId.isBlank()) {
            peticion.getHeaders().set(HEADER, correlationId);
        }
        String autorizacion = autorizacionDeEntrada();
        if (autorizacion != null && !autorizacion.isBlank()) {
            peticion.getHeaders().set(AUTHORIZATION, autorizacion);
        }
        return ejecucion.execute(peticion, cuerpo);
    }

    private static String autorizacionDeEntrada() {
        RequestAttributes atributos = RequestContextHolder.getRequestAttributes();
        if (atributos instanceof ServletRequestAttributes servlet) {
            HttpServletRequest peticion = servlet.getRequest();
            return peticion.getHeader(AUTHORIZATION);
        }
        return null;
    }
}
