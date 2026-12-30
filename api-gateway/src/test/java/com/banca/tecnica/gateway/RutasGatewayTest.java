package com.banca.tecnica.gateway;

import io.netty.handler.codec.http.HttpHeaderNames;
import org.junit.jupiter.api.AfterAll;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.autoconfigure.web.reactive.AutoConfigureWebTestClient;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.core.io.ClassPathResource;
import org.springframework.http.HttpHeaders;
import org.springframework.test.context.DynamicPropertyRegistry;
import org.springframework.test.context.DynamicPropertySource;
import org.springframework.test.web.reactive.server.WebTestClient;
import org.yaml.snakeyaml.Yaml;
import reactor.core.publisher.Mono;
import reactor.netty.DisposableServer;
import reactor.netty.http.server.HttpServer;

import java.io.IOException;
import java.io.InputStream;
import java.util.List;
import java.util.Map;

import static org.assertj.core.api.Assertions.assertThat;

/**
 * Rutas del gateway (F10-T1, PA-05, §1).
 *
 * <p>Dos comprobaciones: que el {@code application.yml} declara las dos rutas de
 * {@code RutasGateway} con el prefijo y el destino que fija la especificación (y las dos
 * de documentación agregada de F10-T4), y que el gateway enruta de verdad por ese prefijo. Como {@code ms-productos} y
 * {@code ms-solicitudes} no tienen que estar levantados, la prueba sustituye las dos URI
 * por servidores HTTP mínimos (reactor-netty) que responden con el servicio y la ruta que
 * recibieron; el resto de la ruta (id y predicado) es el mismo del YAML. Las peticiones
 * llevan un token CLIENTE válido porque el gateway ya tiene su filtro de JWT (F10-T2).</p>
 */
@SpringBootTest(classes = GatewayApplication.class, webEnvironment = SpringBootTest.WebEnvironment.RANDOM_PORT)
@AutoConfigureWebTestClient
class RutasGatewayTest {

    private static final DisposableServer PRODUCTOS = stub("productos");
    private static final DisposableServer SOLICITUDES = stub("solicitudes");

    @Autowired
    private WebTestClient cliente;

    private static DisposableServer stub(String servicio) {
        return HttpServer.create()
                .host("127.0.0.1")
                .port(0)
                .route(rutas -> rutas.get("/**", (peticion, respuesta) -> respuesta
                        .status(200)
                        .header(HttpHeaderNames.CONTENT_TYPE, "application/json")
                        .sendString(Mono.just("{\"servicio\":\"" + servicio + "\",\"ruta\":\""
                                + peticion.fullPath() + "\"}"))))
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
        registro.add("jwt.secret", () -> TokensDePrueba.SECRETO);
        registro.add("jwt.issuer", () -> TokensDePrueba.EMISOR);
    }

    @AfterAll
    static void cerrarStubs() {
        PRODUCTOS.disposeNow();
        SOLICITUDES.disposeNow();
    }

    private String autorizacionCliente() {
        return "Bearer " + TokensDePrueba.token("CLIENTE");
    }

    @Test
    void elPrefijoDeProductosLlegaAlCatalogo() {
        cliente.get().uri("/api/productos/AHO-01")
                .header(HttpHeaders.AUTHORIZATION, autorizacionCliente())
                .exchange()
                .expectStatus().isOk()
                .expectBody()
                .jsonPath("$.servicio").isEqualTo("productos")
                .jsonPath("$.ruta").isEqualTo("/api/productos/AHO-01");
    }

    @Test
    void elPrefijoDeSolicitudesLlegaASolicitudes() {
        cliente.get().uri("/api/solicitudes/5d6e7f80-1a2b-4c3d-9e4f-5a6b7c8d9e0f")
                .header(HttpHeaders.AUTHORIZATION, autorizacionCliente())
                .exchange()
                .expectStatus().isOk()
                .expectBody()
                .jsonPath("$.servicio").isEqualTo("solicitudes")
                .jsonPath("$.ruta").isEqualTo("/api/solicitudes/5d6e7f80-1a2b-4c3d-9e4f-5a6b7c8d9e0f");
    }

    @Test
    void unaRutaFueraDeLosDosPrefijosNoLlegaANingunServicio() {
        cliente.get().uri("/api/otra-cosa")
                .header(HttpHeaders.AUTHORIZATION, autorizacionCliente())
                .exchange()
                .expectStatus().isNotFound();
    }

    @Test
    @SuppressWarnings("unchecked")
    void elYamlDeclaraLasDosRutasDeRutasGateway() throws IOException {
        Map<String, Object> yaml;
        try (InputStream entrada = new ClassPathResource("application.yml").getInputStream()) {
            yaml = new Yaml().load(entrada);
        }
        Map<String, Object> spring = (Map<String, Object>) yaml.get("spring");
        Map<String, Object> cloud = (Map<String, Object>) ((Map<String, Object>) spring.get("cloud")).get("gateway");
        Map<String, Object> webflux = (Map<String, Object>) ((Map<String, Object>) cloud.get("server")).get("webflux");
        List<Map<String, Object>> rutas = (List<Map<String, Object>>) webflux.get("routes");

        assertThat(rutas).hasSize(4);
        assertThat(rutas.get(0))
                .containsEntry("id", "ms-productos")
                .containsEntry("uri", "http://ms-productos:8081")
                .containsEntry("predicates", List.of("Path=/api/productos/**"));
        assertThat(rutas.get(1))
                .containsEntry("id", "ms-solicitudes")
                .containsEntry("uri", "http://ms-solicitudes:8082")
                .containsEntry("predicates", List.of("Path=/api/solicitudes/**"));
        // Documentacion agregada (F10-T4, PA-08)
        assertThat(rutas.get(2))
                .containsEntry("id", "ms-productos-docs")
                .containsEntry("uri", "http://ms-productos:8081")
                .containsEntry("predicates", List.of("Path=/docs/productos/v3/api-docs"))
                .containsEntry("filters", List.of("SetPath=/v3/api-docs"));
        assertThat(rutas.get(3))
                .containsEntry("id", "ms-solicitudes-docs")
                .containsEntry("uri", "http://ms-solicitudes:8082")
                .containsEntry("predicates", List.of("Path=/docs/solicitudes/v3/api-docs"))
                .containsEntry("filters", List.of("SetPath=/v3/api-docs"));
    }
}
