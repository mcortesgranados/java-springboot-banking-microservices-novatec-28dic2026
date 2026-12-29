package com.banca.tecnica.solicitudes.infrastructure.client;

import com.banca.tecnica.solicitudes.domain.exception.CatalogoNoDisponibleException;
import com.banca.tecnica.solicitudes.domain.model.ProductoConsultado;
import com.banca.tecnica.solicitudes.infrastructure.config.CircuitBreakerFactory;
import com.banca.tecnica.solicitudes.infrastructure.config.ResilienciaConfig;
import io.github.resilience4j.circuitbreaker.CircuitBreaker;
import io.github.resilience4j.circuitbreaker.CircuitBreakerConfig;
import io.github.resilience4j.circuitbreaker.CircuitBreakerRegistry;
import io.github.resilience4j.retry.RetryRegistry;
import org.junit.jupiter.api.AfterEach;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;
import org.slf4j.MDC;
import org.springframework.http.HttpStatus;
import org.springframework.http.MediaType;
import org.springframework.mock.web.MockHttpServletRequest;
import org.springframework.test.web.client.ExpectedCount;
import org.springframework.test.web.client.MockRestServiceServer;
import org.springframework.web.client.RestClient;
import org.springframework.web.context.request.RequestContextHolder;
import org.springframework.web.context.request.ServletRequestAttributes;

import java.net.SocketTimeoutException;
import java.time.Duration;

import static org.assertj.core.api.Assertions.assertThat;
import static org.assertj.core.api.Assertions.assertThatThrownBy;
import static org.springframework.test.web.client.match.MockRestRequestMatchers.header;
import static org.springframework.test.web.client.match.MockRestRequestMatchers.requestTo;
import static org.springframework.test.web.client.response.MockRestResponseCreators.withStatus;
import static org.springframework.test.web.client.response.MockRestResponseCreators.withSuccess;

/**
 * Pruebas de {@link ProductoClienteRest} (F7-T5, RT-04): simula la respuesta del catálogo con
 * {@link MockRestServiceServer}, sin red. El cliente se arma con la configuración real de
 * {@link ResilienciaConfig} (ventana de 10 llamadas, umbral 50 %, 3 intentos con 500 ms de
 * espera); la prueba del circuito abierto usa una ventana de 2 llamadas para abrirlo en dos
 * fallos sin esperar a diez.
 */
class ProductoClienteRestTest {

    private static final String BASE = "http://ms-productos:8081";
    private static final String CODIGO = "AHO-01";
    private static final String URL = BASE + "/api/productos/" + CODIGO;

    private static final String PRODUCTO_JSON = """
            {
              "id": "9f1c2a7e-3b4d-4c5e-8f6a-7b8c9d0e1f2a",
              "codigo": "AHO-01",
              "nombre": "Cuenta de ahorros digital",
              "tipo": "CUENTA_AHORROS",
              "descripcion": "Cuenta sin cuota de manejo, apertura en linea.",
              "tasaAnual": 4.25,
              "montoMinimo": 50000.00,
              "moneda": "COP",
              "estado": "ACTIVO",
              "creadoEn": "2026-12-16T15:04:05Z",
              "actualizadoEn": "2026-12-16T15:04:05Z",
              "version": 0
            }
            """;

    private CircuitBreakerRegistry circuitBreakers;
    private RetryRegistry reintentos;
    private MockRestServiceServer servidor;
    private ProductoClienteRest cliente;

    @BeforeEach
    void montar() {
        circuitBreakers = CircuitBreakerRegistry.of(ResilienciaConfig.circuitBreakerConfig());
        reintentos = RetryRegistry.of(ResilienciaConfig.retryConfig());
        cliente = cliente(circuitBreakers, reintentos);
    }

    @AfterEach
    void limpiar() {
        MDC.clear();
        RequestContextHolder.resetRequestAttributes();
    }

    /** Arma el cliente con un {@link RestClient} que responde con el servidor simulado. */
    private ProductoClienteRest cliente(CircuitBreakerRegistry breakers, RetryRegistry retry) {
        RestClient.Builder builder = RestClient.builder();
        servidor = MockRestServiceServer.bindTo(builder).ignoreExpectOrder(true).build();
        RestClient restClient = builder.baseUrl(BASE)
                .requestInterceptor(new CorrelationIdInterceptor())
                .build();
        return new ProductoClienteRest(restClient, new CircuitBreakerFactory(breakers), retry);
    }

    private CircuitBreaker catalogo() {
        return circuitBreakers.circuitBreaker(ResilienciaConfig.INSTANCIA);
    }

    // ---------------------------------------------------------------- 200 y 404

    @Test
    @DisplayName("200 con ProductoResponse se convierte en ProductoConsultado con la instantánea")
    void respuesta200DevuelveLaInstantanea() {
        servidor.expect(ExpectedCount.once(), requestTo(URL))
                .andRespond(withSuccess(PRODUCTO_JSON, MediaType.APPLICATION_JSON));

        ProductoConsultado producto = cliente.obtenerProducto(CODIGO);

        assertThat(producto).isNotNull();
        assertThat(producto.codigo()).isEqualTo("AHO-01");
        assertThat(producto.nombre()).isEqualTo("Cuenta de ahorros digital");
        assertThat(producto.moneda()).isEqualTo("COP");
        assertThat(producto.montoMinimo()).isEqualByComparingTo("50000.00");
        assertThat(producto.tasaAnual()).isEqualByComparingTo("4.25");
        assertThat(producto.activo()).isTrue();
        servidor.verify();
        assertThat(catalogo().getMetrics().getNumberOfFailedCalls()).isZero();
    }

    @Test
    @DisplayName("un producto INACTIVO llega con activo = false")
    void productoInactivoLlegaConActivoFalso() {
        String inactivo = PRODUCTO_JSON.replace("\"estado\": \"ACTIVO\"", "\"estado\": \"INACTIVO\"");
        servidor.expect(ExpectedCount.once(), requestTo(URL))
                .andRespond(withSuccess(inactivo, MediaType.APPLICATION_JSON));

        ProductoConsultado producto = cliente.obtenerProducto(CODIGO);

        assertThat(producto).isNotNull();
        assertThat(producto.activo()).isFalse();
    }

    @Test
    @DisplayName("404 devuelve null (PRODUCTO_NO_EXISTE), no se reintenta y no suma fallo al circuito")
    void respuesta404DevuelveNull() {
        servidor.expect(ExpectedCount.once(), requestTo(URL))
                .andRespond(withStatus(HttpStatus.NOT_FOUND)
                        .contentType(MediaType.APPLICATION_JSON)
                        .body("{\"codigo\":\"PRODUCTO_NO_ENCONTRADO\",\"mensaje\":\"no existe\"}"));

        ProductoConsultado producto = cliente.obtenerProducto(CODIGO);

        assertThat(producto).isNull();
        servidor.verify();
        assertThat(catalogo().getState()).isEqualTo(CircuitBreaker.State.CLOSED);
        assertThat(catalogo().getMetrics().getNumberOfFailedCalls()).isZero();
    }

    // ---------------------------------------------------------------- 5xx, timeout, 4xx

    @Test
    @DisplayName("500 se reintenta dos veces (3 intentos) y acaba en CatalogoNoDisponibleException; la ventana cuenta 1 llamada lógica")
    void respuesta500SeReintentaYAcabaEn503() {
        servidor.expect(ExpectedCount.times(3), requestTo(URL))
                .andRespond(withStatus(HttpStatus.INTERNAL_SERVER_ERROR));

        assertThatThrownBy(() -> cliente.obtenerProducto(CODIGO))
                .isInstanceOf(CatalogoNoDisponibleException.class)
                .satisfies(e -> {
                    CatalogoNoDisponibleException ex = (CatalogoNoDisponibleException) e;
                    assertThat(ex.codigo()).isEqualTo("CATALOGO_NO_DISPONIBLE");
                    assertThat(ex.httpStatus()).isEqualTo(HttpStatus.SERVICE_UNAVAILABLE);
                });

        servidor.verify();
        assertThat(catalogo().getMetrics().getNumberOfBufferedCalls()).isEqualTo(1);
        assertThat(catalogo().getMetrics().getNumberOfFailedCalls()).isEqualTo(1);
    }

    @Test
    @DisplayName("un timeout de lectura se reintenta y acaba en CatalogoNoDisponibleException")
    void timeoutSeReintentaYAcabaEn503() {
        servidor.expect(ExpectedCount.times(3), requestTo(URL))
                .andRespond(peticion -> {
                    throw new SocketTimeoutException("Read timed out");
                });

        assertThatThrownBy(() -> cliente.obtenerProducto(CODIGO))
                .isInstanceOf(CatalogoNoDisponibleException.class);

        servidor.verify();
        assertThat(catalogo().getMetrics().getNumberOfBufferedCalls()).isEqualTo(1);
        assertThat(catalogo().getMetrics().getNumberOfFailedCalls()).isEqualTo(1);
    }

    @Test
    @DisplayName("un 400 no se reintenta, no abre el circuito y se traduce en 503")
    void respuesta400NoSeReintentaNiAbreElCircuito() {
        servidor.expect(ExpectedCount.once(), requestTo(URL))
                .andRespond(withStatus(HttpStatus.BAD_REQUEST));

        assertThatThrownBy(() -> cliente.obtenerProducto(CODIGO))
                .isInstanceOf(CatalogoNoDisponibleException.class);

        servidor.verify();
        assertThat(catalogo().getState()).isEqualTo(CircuitBreaker.State.CLOSED);
        assertThat(catalogo().getMetrics().getNumberOfFailedCalls()).isZero();
    }

    // ---------------------------------------------------------------- circuito abierto

    @Test
    @DisplayName("con el circuito abierto no sale ninguna petición: el fallback responde 503")
    void circuitoAbiertoNoLlamaAlCatalogo() {
        CircuitBreakerConfig rapida = CircuitBreakerConfig.custom()
                .slidingWindowType(CircuitBreakerConfig.SlidingWindowType.COUNT_BASED)
                .slidingWindowSize(2)
                .minimumNumberOfCalls(2)
                .failureRateThreshold(50)
                .waitDurationInOpenState(Duration.ofMinutes(5))
                .permittedNumberOfCallsInHalfOpenState(3)
                .ignoreExceptions(CatalogoNoDisponibleException.class)
                .build();
        CircuitBreakerRegistry breakers = CircuitBreakerRegistry.of(rapida);
        RetryRegistry retry = RetryRegistry.of(ResilienciaConfig.retryConfig());
        ProductoClienteRest conCircuitoRapido = cliente(breakers, retry);
        CircuitBreaker circuito = breakers.circuitBreaker(ResilienciaConfig.INSTANCIA);

        // dos llamadas lógicas fallidas (cada una con sus 3 intentos) abren el circuito
        servidor.expect(ExpectedCount.times(6), requestTo(URL))
                .andRespond(withStatus(HttpStatus.INTERNAL_SERVER_ERROR));
        for (int i = 0; i < 2; i++) {
            assertThatThrownBy(() -> conCircuitoRapido.obtenerProducto(CODIGO))
                    .isInstanceOf(CatalogoNoDisponibleException.class);
        }
        servidor.verify();
        assertThat(circuito.getState()).isEqualTo(CircuitBreaker.State.OPEN);

        // la tercera ni siquiera intenta la petición: el servidor no espera nada más
        assertThatThrownBy(() -> conCircuitoRapido.obtenerProducto(CODIGO))
                .isInstanceOf(CatalogoNoDisponibleException.class);
        servidor.verify();
        assertThat(circuito.getMetrics().getNumberOfNotPermittedCalls()).isEqualTo(1);
        assertThat(circuito.getMetrics().getNumberOfFailedCalls()).isEqualTo(2);
    }

    // ---------------------------------------------------------------- correlación y token

    @Test
    @DisplayName("envía X-Correlation-Id desde el MDC y reenvía el Authorization de la petición de entrada")
    void enviaCorrelacionYReenviaElToken() {
        MDC.put(CorrelationIdInterceptor.CLAVE_MDC, "corr-7f3a");
        MockHttpServletRequest peticionEntrante = new MockHttpServletRequest();
        peticionEntrante.addHeader("Authorization", "Bearer token-del-asesor");
        RequestContextHolder.setRequestAttributes(new ServletRequestAttributes(peticionEntrante));

        servidor.expect(ExpectedCount.once(), requestTo(URL))
                .andExpect(header("X-Correlation-Id", "corr-7f3a"))
                .andExpect(header("Authorization", "Bearer token-del-asesor"))
                .andRespond(withSuccess(PRODUCTO_JSON, MediaType.APPLICATION_JSON));

        ProductoConsultado producto = cliente.obtenerProducto(CODIGO);

        assertThat(producto).isNotNull();
        servidor.verify();
    }

    @Test
    @DisplayName("sin Authorization de entrada (consumidor del evento) no se envía la cabecera; la correlación sí")
    void sinPeticionDeEntradaSoloEnviaCorrelacion() {
        MDC.put(CorrelationIdInterceptor.CLAVE_MDC, "corr-evento-1");

        servidor.expect(ExpectedCount.once(), requestTo(URL))
                .andExpect(header("X-Correlation-Id", "corr-evento-1"))
                .andExpect(peticion -> assertThat(peticion.getHeaders().getFirst("Authorization")).isNull())
                .andRespond(withSuccess(PRODUCTO_JSON, MediaType.APPLICATION_JSON));

        assertThat(cliente.obtenerProducto(CODIGO)).isNotNull();
        servidor.verify();
    }
}
