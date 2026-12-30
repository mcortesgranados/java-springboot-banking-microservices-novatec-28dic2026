package com.banca.tecnica.gateway;

import org.junit.jupiter.api.AfterAll;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.autoconfigure.web.reactive.AutoConfigureWebTestClient;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.http.HttpHeaders;
import org.springframework.test.context.DynamicPropertyRegistry;
import org.springframework.test.context.DynamicPropertySource;
import org.springframework.test.web.reactive.server.WebTestClient;
import reactor.core.publisher.Mono;
import reactor.netty.DisposableServer;
import reactor.netty.http.server.HttpServer;

/**
 * Documentación agregada y salud del gateway (F10-T4, PA-08, §14.2).
 *
 * <p>Swagger UI vive en {@code /swagger-ui.html} del 8080 y se alimenta de
 * {@code /v3/api-docs/swagger-config}, que lista un documento por servicio. Cada documento
 * se pide al gateway en {@code /docs/<servicio>/v3/api-docs} sin token y el gateway lo
 * reescribe a {@code /v3/api-docs} del servicio correspondiente (stub de reactor-netty en
 * esta prueba, que devuelve qué servicio y ruta recibió). {@code /actuator/health} responde
 * UP sin token para VER-02.</p>
 */
@SpringBootTest(classes = GatewayApplication.class, webEnvironment = SpringBootTest.WebEnvironment.RANDOM_PORT)
@AutoConfigureWebTestClient
class DocumentacionGatewayTest {

    private static final DisposableServer PRODUCTOS = stub("productos");
    private static final DisposableServer SOLICITUDES = stub("solicitudes");

    @Autowired
    private WebTestClient cliente;

    private static DisposableServer stub(String servicio) {
        return HttpServer.create()
                .host("127.0.0.1")
                .port(0)
                .route(rutas -> rutas.get("/v3/api-docs", (peticion, respuesta) -> respuesta
                        .status(200)
                        .header(HttpHeaders.CONTENT_TYPE, "application/json")
                        .sendString(Mono.just("{\"openapi\":\"3.0.1\",\"servicio\":\"" + servicio
                                + "\",\"ruta\":\"" + peticion.fullPath() + "\"}"))))
                .bindNow();
    }

    @DynamicPropertySource
    static void propiedades(DynamicPropertyRegistry registro) {
        registro.add("spring.cloud.gateway.server.webflux.routes[0].id", () -> "ms-productos");
        registro.add("spring.cloud.gateway.server.webflux.routes[0].uri",
                () -> "http://127.0.0.1:" + PRODUCTOS.port());
        registro.add("spring.cloud.gateway.server.webflux.routes[0].predicates[0]",
                () -> "Path=/api/productos/**");
        registro.add("spring.cloud.gateway.server.webflux.routes[1].id", () -> "ms-solicitudes");
        registro.add("spring.cloud.gateway.server.webflux.routes[1].uri",
                () -> "http://127.0.0.1:" + SOLICITUDES.port());
        registro.add("spring.cloud.gateway.server.webflux.routes[1].predicates[0]",
                () -> "Path=/api/solicitudes/**");
        registro.add("spring.cloud.gateway.server.webflux.routes[2].id", () -> "ms-productos-docs");
        registro.add("spring.cloud.gateway.server.webflux.routes[2].uri",
                () -> "http://127.0.0.1:" + PRODUCTOS.port());
        registro.add("spring.cloud.gateway.server.webflux.routes[2].predicates[0]",
                () -> "Path=/docs/productos/v3/api-docs");
        registro.add("spring.cloud.gateway.server.webflux.routes[2].filters[0]", () -> "SetPath=/v3/api-docs");
        registro.add("spring.cloud.gateway.server.webflux.routes[3].id", () -> "ms-solicitudes-docs");
        registro.add("spring.cloud.gateway.server.webflux.routes[3].uri",
                () -> "http://127.0.0.1:" + SOLICITUDES.port());
        registro.add("spring.cloud.gateway.server.webflux.routes[3].predicates[0]",
                () -> "Path=/docs/solicitudes/v3/api-docs");
        registro.add("spring.cloud.gateway.server.webflux.routes[3].filters[0]", () -> "SetPath=/v3/api-docs");
        registro.add("jwt.secret", () -> TokensDePrueba.SECRETO);
        registro.add("jwt.issuer", () -> TokensDePrueba.EMISOR);
    }

    @AfterAll
    static void cerrarStubs() {
        PRODUCTOS.disposeNow();
        SOLICITUDES.disposeNow();
    }

    @Test
    void swaggerUiExisteYRedirigeALaPaginaDeSwagger() {
        cliente.get().uri("/swagger-ui.html")
                .exchange()
                .expectStatus().is3xxRedirection()
                .expectHeader().valueMatches(HttpHeaders.LOCATION, ".*swagger-ui.*");
    }

    @Test
    void laConfiguracionDeSwaggerListaUnDocumentoPorServicio() {
        cliente.get().uri("/v3/api-docs/swagger-config")
                .exchange()
                .expectStatus().isOk()
                .expectBody()
                .jsonPath("$.urls.length()").isEqualTo(2)
                .jsonPath("$.urls[0].name").isEqualTo("ms-productos")
                .jsonPath("$.urls[0].url").isEqualTo("/docs/productos/v3/api-docs")
                .jsonPath("$.urls[1].name").isEqualTo("ms-solicitudes")
                .jsonPath("$.urls[1].url").isEqualTo("/docs/solicitudes/v3/api-docs");
    }

    @Test
    void elDocumentoDeProductosLlegaSinTokenYConLaRutaReescrita() {
        cliente.get().uri("/docs/productos/v3/api-docs")
                .exchange()
                .expectStatus().isOk()
                .expectBody()
                .jsonPath("$.servicio").isEqualTo("productos")
                .jsonPath("$.ruta").isEqualTo("/v3/api-docs");
    }

    @Test
    void elDocumentoDeSolicitudesLlegaSinTokenYConLaRutaReescrita() {
        cliente.get().uri("/docs/solicitudes/v3/api-docs")
                .exchange()
                .expectStatus().isOk()
                .expectBody()
                .jsonPath("$.servicio").isEqualTo("solicitudes")
                .jsonPath("$.ruta").isEqualTo("/v3/api-docs");
    }

    @Test
    void abrirLaDocumentacionNoAbreLasRutasDeApi() {
        // /docs/** es documentacion publica; /api/** sigue pidiendo token.
        cliente.get().uri("/api/productos/AHO-01")
                .exchange()
                .expectStatus().isUnauthorized()
                .expectBody().jsonPath("$.codigo").isEqualTo("NO_AUTENTICADO");
    }

    @Test
    void elHealthDelGatewayRespondeUpSinToken() {
        cliente.get().uri("/actuator/health")
                .exchange()
                .expectStatus().isOk()
                .expectBody().jsonPath("$.status").isEqualTo("UP");
    }
}
