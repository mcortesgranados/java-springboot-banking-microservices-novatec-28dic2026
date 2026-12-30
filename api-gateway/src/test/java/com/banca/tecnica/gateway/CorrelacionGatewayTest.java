package com.banca.tecnica.gateway;

import com.banca.tecnica.gateway.web.CorrelationIdGlobalFilter;
import com.jayway.jsonpath.JsonPath;
import org.junit.jupiter.api.AfterAll;
import org.slf4j.MDC;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.autoconfigure.web.reactive.AutoConfigureWebTestClient;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.boot.test.context.TestConfiguration;
import org.springframework.cloud.gateway.filter.GatewayFilterChain;
import org.springframework.cloud.gateway.filter.GlobalFilter;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Import;
import org.springframework.core.Ordered;
import org.springframework.http.HttpHeaders;
import org.springframework.test.context.DynamicPropertyRegistry;
import org.springframework.test.context.DynamicPropertySource;
import org.springframework.test.web.reactive.server.EntityExchangeResult;
import org.springframework.test.web.reactive.server.WebTestClient;
import reactor.core.publisher.Mono;
import reactor.netty.DisposableServer;
import org.springframework.web.server.ServerWebExchange;
import reactor.netty.http.server.HttpServer;

import java.util.UUID;
import java.util.concurrent.atomic.AtomicReference;

import static org.assertj.core.api.Assertions.assertThat;

/**
 * Propagación de cabeceras del gateway (F10-T3, PA-07, §3.4): {@code Authorization} y
 * {@code X-Correlation-Id}.
 *
 * <p>El servidor stub responde con lo que recibió: el valor de {@code Authorization} y el de
 * {@code X-Correlation-Id}. Así se comprueba que el token llega intacto al servicio, que el
 * identificador que entra vuelve en la cabecera de la respuesta, y que si el cliente no lo
 * manda el gateway genera un UUID que es el mismo que ve el servicio. También se cubre que
 * los rechazos (401 y 403 del {@code JwtGlobalFilter}) llevan identificador.</p>
 */
@SpringBootTest(classes = GatewayApplication.class, webEnvironment = SpringBootTest.WebEnvironment.RANDOM_PORT)
@AutoConfigureWebTestClient
@Import(CorrelacionGatewayTest.SondaMdc.class)
class CorrelacionGatewayTest {

    private static final DisposableServer SERVICIO = HttpServer.create()
            .host("127.0.0.1")
            .port(0)
            .handle((peticion, respuesta) -> {
                String autorizacion = peticion.requestHeaders().get(HttpHeaders.AUTHORIZATION);
                String correlacion = peticion.requestHeaders().get(CorrelationIdGlobalFilter.HEADER);
                String cuerpo = "{\"authorization\":\"" + autorizacion + "\",\"correlationId\":\"" + correlacion + "\"}";
                return respuesta.status(200)
                        .header(HttpHeaders.CONTENT_TYPE, "application/json")
                        // el servicio real también devuelve X-Correlation-Id en su respuesta
                        .header(CorrelationIdGlobalFilter.HEADER, correlacion)
                        .sendString(Mono.just(cuerpo))
                        .then();
            })
            .bindNow();

    @Autowired
    private WebTestClient cliente;

    @DynamicPropertySource
    static void propiedades(DynamicPropertyRegistry registro) {
        registro.add("spring.cloud.gateway.server.webflux.routes[0].id", () -> "ms-productos");
        registro.add("spring.cloud.gateway.server.webflux.routes[0].uri",
                () -> "http://127.0.0.1:" + SERVICIO.port());
        registro.add("spring.cloud.gateway.server.webflux.routes[0].predicates[0]",
                () -> "Path=/api/productos/**");
        registro.add("spring.cloud.gateway.server.webflux.routes[1].id", () -> "ms-solicitudes");
        registro.add("spring.cloud.gateway.server.webflux.routes[1].uri",
                () -> "http://127.0.0.1:" + SERVICIO.port());
        registro.add("spring.cloud.gateway.server.webflux.routes[1].predicates[0]",
                () -> "Path=/api/solicitudes/**");
        registro.add("jwt.secret", () -> TokensDePrueba.SECRETO);
        registro.add("jwt.issuer", () -> TokensDePrueba.EMISOR);
    }

    @AfterAll
    static void cerrarStub() {
        SERVICIO.disposeNow();
    }

    /** Filtro de prueba entre el de correlacion (-200) y el de JWT (-100): mira el MDC. */
    static class SondaMdc implements GlobalFilter, Ordered {

        static final AtomicReference<String> CORRELACION_EN_MDC = new AtomicReference<>();

        @Override
        public Mono<Void> filter(ServerWebExchange exchange, GatewayFilterChain cadena) {
            CORRELACION_EN_MDC.set(MDC.get(CorrelationIdGlobalFilter.MDC_KEY));
            return cadena.filter(exchange);
        }

        @Override
        public int getOrder() {
            return -150;
        }
    }

    @TestConfiguration
    static class SondaMdcConfiguracion {

        @Bean
        SondaMdc sondaMdc() {
            return new SondaMdc();
        }
    }

    @Test
    void elIdentificadorQueEntraVuelveEnLaRespuestaYLlegaAlServicio() {
        String token = "Bearer " + TokensDePrueba.token("ADMINISTRADOR");
        cliente.post().uri("/api/productos")
                .header(HttpHeaders.AUTHORIZATION, token)
                .header(CorrelationIdGlobalFilter.HEADER, "corr-entrada-01")
                .exchange()
                .expectStatus().isOk()
                .expectHeader().valueEquals(CorrelationIdGlobalFilter.HEADER, "corr-entrada-01")
                .expectBody()
                .jsonPath("$.correlationId").isEqualTo("corr-entrada-01")
                .jsonPath("$.authorization").isEqualTo(token);
    }

    @Test
    void elServicioQueDevuelveSuPropiaCabeceraNoDuplicaLaDelGateway() {
        EntityExchangeResult<String> resultado = cliente.get().uri("/api/productos/AHO-01")
                .header(HttpHeaders.AUTHORIZATION, "Bearer " + TokensDePrueba.token("CLIENTE"))
                .header(CorrelationIdGlobalFilter.HEADER, "corr-unica-01")
                .exchange()
                .expectStatus().isOk()
                .expectBody(String.class).returnResult();

        assertThat(resultado.getResponseHeaders().get(CorrelationIdGlobalFilter.HEADER))
                .containsExactly("corr-unica-01");
        String enServicio = JsonPath.read(resultado.getResponseBody(), "$.correlationId");
        assertThat(enServicio).isEqualTo("corr-unica-01");
    }

    @Test
    void sinIdentificadorElGatewayGeneraUnUuidQueEsElMismoEnServicioYRespuesta() {
        EntityExchangeResult<String> resultado = cliente.get().uri("/api/productos/AHO-01")
                .header(HttpHeaders.AUTHORIZATION, "Bearer " + TokensDePrueba.token("CLIENTE"))
                .exchange()
                .expectStatus().isOk()
                .expectHeader().exists(CorrelationIdGlobalFilter.HEADER)
                .expectBody(String.class).returnResult();

        String enRespuesta = resultado.getResponseHeaders().getFirst(CorrelationIdGlobalFilter.HEADER);
        String enServicio = JsonPath.read(resultado.getResponseBody(), "$.correlationId");
        assertThat(enRespuesta).isNotBlank();
        assertThat(UUID.fromString(enRespuesta)).isNotNull();
        assertThat(enServicio).isEqualTo(enRespuesta);
    }

    @Test
    void unIdentificadorEnBlancoTambienSeSustituyePorUnoGenerado() {
        EntityExchangeResult<String> resultado = cliente.get().uri("/api/productos/AHO-01")
                .header(HttpHeaders.AUTHORIZATION, "Bearer " + TokensDePrueba.token("CLIENTE"))
                .header(CorrelationIdGlobalFilter.HEADER, "   ")
                .exchange()
                .expectStatus().isOk()
                .expectBody(String.class).returnResult();

        String enRespuesta = resultado.getResponseHeaders().getFirst(CorrelationIdGlobalFilter.HEADER);
        String enServicio = JsonPath.read(resultado.getResponseBody(), "$.correlationId");
        assertThat(enRespuesta).isNotBlank();
        assertThat(UUID.fromString(enRespuesta)).isNotNull();
        assertThat(enServicio).isEqualTo(enRespuesta);
    }

    @Test
    void el401SinTokenLlevaIdentificadorGeneradoEnCabeceraYCuerpo() {
        EntityExchangeResult<String> resultado = cliente.get().uri("/api/productos/AHO-01")
                .exchange()
                .expectStatus().isUnauthorized()
                .expectHeader().exists(CorrelationIdGlobalFilter.HEADER)
                .expectBody(String.class).returnResult();

        String enCabecera = resultado.getResponseHeaders().getFirst(CorrelationIdGlobalFilter.HEADER);
        String enCuerpo = JsonPath.read(resultado.getResponseBody(), "$.correlationId");
        assertThat(UUID.fromString(enCabecera)).isNotNull();
        assertThat(enCuerpo).isEqualTo(enCabecera);
    }

    @Test
    void el403LlevaElIdentificadorQueEntraEnCabeceraYCuerpo() {
        cliente.post().uri("/api/productos")
                .header(HttpHeaders.AUTHORIZATION, "Bearer " + TokensDePrueba.token("ASESOR"))
                .header(CorrelationIdGlobalFilter.HEADER, "corr-403-01")
                .exchange()
                .expectStatus().isForbidden()
                .expectHeader().valueEquals(CorrelationIdGlobalFilter.HEADER, "corr-403-01")
                .expectBody()
                .jsonPath("$.codigo").isEqualTo("SIN_PERMISO")
                .jsonPath("$.correlationId").isEqualTo("corr-403-01");
    }

    @Test
    void elIdentificadorQuedaEnElMdcMientrasCorreLaCadena() {
        SondaMdc.CORRELACION_EN_MDC.set(null);
        cliente.get().uri("/api/productos/AHO-01")
                .header(HttpHeaders.AUTHORIZATION, "Bearer " + TokensDePrueba.token("CLIENTE"))
                .header(CorrelationIdGlobalFilter.HEADER, "corr-mdc-01")
                .exchange()
                .expectStatus().isOk();
        assertThat(SondaMdc.CORRELACION_EN_MDC.get()).isEqualTo("corr-mdc-01");
    }

    @Test
    void elTokenDeUnClienteLlegaIntactoAlServicioDeSolicitudes() {
        String token = "Bearer " + TokensDePrueba.token("CLIENTE");
        cliente.get().uri("/api/solicitudes/5d6e7f80-1a2b-4c3d-9e4f-5a6b7c8d9e0f")
                .header(HttpHeaders.AUTHORIZATION, token)
                .exchange()
                .expectStatus().isOk()
                .expectBody()
                .jsonPath("$.authorization").isEqualTo(token);
    }
}
