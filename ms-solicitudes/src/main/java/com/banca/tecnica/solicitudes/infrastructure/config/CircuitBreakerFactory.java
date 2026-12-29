package com.banca.tecnica.solicitudes.infrastructure.config;

import io.github.resilience4j.circuitbreaker.CircuitBreaker;
import io.github.resilience4j.circuitbreaker.CircuitBreakerRegistry;

/**
 * Fachada mínima del circuit breaker con el contrato publicado en §10.2
 * ({@code cbFactory.create("catalogo")} para obtener el circuito de la instancia y
 * {@code cb.executeSupplier(supplier)} para pasar por él).
 *
 * <p>Resilience4j 1.x traía {@code Resilience4JCircuitBreakerFactory} en su módulo de Spring
 * con un {@code run(supplier, fallback)}; el starter 2.4.0 para Spring Boot 3 ya no la
 * incluye y el {@code CircuitBreaker} de la librería solo ofrece {@code executeSupplier}, que
 * propaga la excepción. ms-solicitudes conserva la fachada para no cambiar los nombres
 * publicados en el diagrama de clases 4 y 5 y en la especificación; el fallback (COM-03) lo
 * aplica {@code ProductoClienteRest} al capturar la excepción.</p>
 */
public class CircuitBreakerFactory {

    private final CircuitBreakerRegistry registry;

    public CircuitBreakerFactory(CircuitBreakerRegistry registry) {
        this.registry = registry;
    }

    /** Devuelve el circuit breaker de la instancia indicada; la primera llamada lo crea. */
    public CircuitBreaker create(String nombre) {
        return registry.circuitBreaker(nombre);
    }
}
