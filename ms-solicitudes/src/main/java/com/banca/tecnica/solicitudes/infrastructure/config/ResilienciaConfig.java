package com.banca.tecnica.solicitudes.infrastructure.config;

import com.banca.tecnica.solicitudes.domain.exception.CatalogoNoDisponibleException;
import io.github.resilience4j.circuitbreaker.CircuitBreakerConfig;
import io.github.resilience4j.circuitbreaker.CircuitBreakerRegistry;
import io.github.resilience4j.retry.RetryConfig;
import io.github.resilience4j.retry.RetryRegistry;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;
import org.springframework.web.client.HttpServerErrorException;
import org.springframework.web.client.ResourceAccessException;

import java.io.IOException;
import java.time.Duration;

/**
 * Resiliencia de la llamada al catálogo (PA-03, §10.2). Declara los registros de Resilience4j
 * y la fachada {@code circuitBreakerFactory()}; los valores de la instancia {@code catalogo}
 * viven aquí (no en {@code resilience4j.*} de {@code application.yml}), como dicen la nota de
 * la máquina del circuito y la tabla de arquitectura.
 *
 * <p>Composición: el circuit breaker envuelve al reintento, de modo que la ventana cuenta
 * llamadas lógicas y no intentos. Los valores por defecto de la librería no sirven para la
 * ventana publicada: {@code minimumNumberOfCalls} vale 100 y el circuito no llegaría a abrirse
 * con una ventana de 10; se fija en 10.</p>
 */
@Configuration
public class ResilienciaConfig {

    /** Nombre de la instancia de circuit breaker y de retry (§10.2, decisión). */
    public static final String INSTANCIA = "catalogo";

    @Bean
    public CircuitBreakerRegistry circuitBreakerRegistry() {
        return CircuitBreakerRegistry.of(circuitBreakerConfig());
    }

    @Bean
    public RetryRegistry retryRegistry() {
        return RetryRegistry.of(retryConfig());
    }

    @Bean
    public CircuitBreakerFactory circuitBreakerFactory(CircuitBreakerRegistry circuitBreakerRegistry) {
        return new CircuitBreakerFactory(circuitBreakerRegistry);
    }

    /**
     * Ventana COUNT_BASED de 10 llamadas, umbral del 50 %, 30 s en abierto, 3 sondas en
     * semiabierto y transición automática. Un 4xx distinto de 404 se traduce en
     * {@link CatalogoNoDisponibleException} y no cuenta como fallo: hubo respuesta.
     */
    public static CircuitBreakerConfig circuitBreakerConfig() {
        return CircuitBreakerConfig.custom()
                .slidingWindowType(CircuitBreakerConfig.SlidingWindowType.COUNT_BASED)
                .slidingWindowSize(10)
                .minimumNumberOfCalls(10)
                .failureRateThreshold(50)
                .waitDurationInOpenState(Duration.ofSeconds(30))
                .permittedNumberOfCallsInHalfOpenState(3)
                .automaticTransitionFromOpenToHalfOpenEnabled(true)
                .ignoreExceptions(CatalogoNoDisponibleException.class)
                .build();
    }

    /**
     * Tres intentos (la llamada y dos reintentos) con 500 ms de espera. Se reintentan los
     * errores de conexión, los timeouts y los 5xx: una llamada que agota los reintentos es un
     * solo fallo para la ventana del circuito.
     */
    public static RetryConfig retryConfig() {
        return RetryConfig.custom()
                .maxAttempts(3)
                .waitDuration(Duration.ofMillis(500))
                .retryExceptions(IOException.class, ResourceAccessException.class, HttpServerErrorException.class)
                .build();
    }
}
