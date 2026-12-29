package com.banca.tecnica.gateway;

import org.junit.jupiter.api.AfterAll;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.params.ParameterizedTest;
import org.junit.jupiter.params.provider.Arguments;
import org.junit.jupiter.params.provider.MethodSource;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.autoconfigure.web.reactive.AutoConfigureWebTestClient;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.http.HttpHeaders;
import org.springframework.http.HttpMethod;
import org.springframework.test.context.DynamicPropertyRegistry;
import org.springframework.test.context.DynamicPropertySource;
import org.springframework.test.web.reactive.server.WebTestClient;
import reactor.core.publisher.Mono;
import reactor.netty.DisposableServer;
import reactor.netty.http.server.HttpServer;

import java.util.concurrent.atomic.AtomicInteger;
import java.util.stream.Stream;

import static org.assertj.core.api.Assertions.assertThat;

/**
 * Filtro global de JWT del gateway (F10-T2, PA-06, §3.3 y matriz de roles de §5).
 *
 * <p>El contexto es el de {@link GatewayApplication} con las dos rutas apuntando a un
 * servidor stub de reactor-netty que cuenta las peticiones que le llegan y responde 200 con
 * el metodo recibido. Asi se comprueba, para cada combinacion de la matriz, que el gateway
 * deja pasar (el stub cuenta 1) o que rechaza antes de enrutar (el stub cuenta 0).</p>
 */
@SpringBootTest(classes = GatewayApplication.class, webEnvironment = SpringBootTest.WebEnvironment.RANDOM_PORT)
@AutoConfigureWebTestClient
class JwtGlobalFilterTest {

    private static final String ID_SOLICITUD = "5d6e7f80-1a2b-4c3d-9e4f-5a6b7c8d9e0f";
    private static final AtomicInteger PETICIONES = new AtomicInteger();

    private static final DisposableServer SERVICIO = HttpServer.create()
            .host("127.0.0.1")
            .port(0)
            .handle((peticion, respuesta) -> {
                PETICIONES.incrementAndGet();
                return respuesta.status(200)
                        .header("Content-Type", "application/json")
                        .sendString(Mono.just("{\"metodo\":\"" + peticion.method().name() + "\"}"))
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

    @BeforeEach
    void reiniciarContador() {
        PETICIONES.set(0);
    }

    private WebTestClient.ResponseSpec pedir(HttpMethod metodo, String ruta, String token) {
        WebTestClient.RequestBodySpec peticion = cliente.method(metodo).uri(ruta);
        if (token != null) {
            peticion.header(HttpHeaders.AUTHORIZATION, token);
        }
        return peticion.exchange();
    }

    @Test
    void sinTokenResponde401YNoLlegaAlServicio() {
        pedir(HttpMethod.GET, "/api/productos/AHO-01", null)
                .expectStatus().isUnauthorized()
                .expectBody()
                .jsonPath("$.codigo").isEqualTo("NO_AUTENTICADO")
                .jsonPath("$.mensaje").isEqualTo("El token es obligatorio o no es válido.");
        assertThat(PETICIONES.get()).isZero();
    }

    @Test
    void laCabeceraSinBearerNoVale() {
        pedir(HttpMethod.GET, "/api/productos/AHO-01", TokensDePrueba.token("ADMINISTRADOR"))
                .expectStatus().isUnauthorized()
                .expectBody().jsonPath("$.codigo").isEqualTo("NO_AUTENTICADO");
        assertThat(PETICIONES.get()).isZero();
    }

    @Test
    void unTextoQueNoEsUnJwtResponde401() {
        pedir(HttpMethod.GET, "/api/productos/AHO-01", "Bearer esto-no-es-un-jwt")
                .expectStatus().isUnauthorized()
                .expectBody().jsonPath("$.codigo").isEqualTo("NO_AUTENTICADO");
        assertThat(PETICIONES.get()).isZero();
    }

    @Test
    void unaFirmaDeOtraClaveResponde401() {
        pedir(HttpMethod.GET, "/api/productos/AHO-01", "Bearer " + TokensDePrueba.conOtraFirma("ADMINISTRADOR"))
                .expectStatus().isUnauthorized()
                .expectBody().jsonPath("$.codigo").isEqualTo("NO_AUTENTICADO");
        assertThat(PETICIONES.get()).isZero();
    }

    @Test
    void unTokenVencidoResponde401() {
        pedir(HttpMethod.GET, "/api/productos/AHO-01", "Bearer " + TokensDePrueba.vencido("ADMINISTRADOR"))
                .expectStatus().isUnauthorized()
                .expectBody().jsonPath("$.codigo").isEqualTo("NO_AUTENTICADO");
        assertThat(PETICIONES.get()).isZero();
    }

    @Test
    void unTokenDeOtroEmisorResponde401() {
        pedir(HttpMethod.GET, "/api/productos/AHO-01", "Bearer " + TokensDePrueba.deOtroEmisor("ADMINISTRADOR"))
                .expectStatus().isUnauthorized()
                .expectBody().jsonPath("$.codigo").isEqualTo("NO_AUTENTICADO");
        assertThat(PETICIONES.get()).isZero();
    }

    @Test
    void sinRolesResponde403() {
        pedir(HttpMethod.GET, "/api/productos/AHO-01", "Bearer " + TokensDePrueba.token())
                .expectStatus().isForbidden()
                .expectBody()
                .jsonPath("$.codigo").isEqualTo("SIN_PERMISO")
                .jsonPath("$.mensaje").isEqualTo("El rol del token no alcanza para esta operación.");
        assertThat(PETICIONES.get()).isZero();
    }

    @Test
    void unRolDesconocidoNoAlcanza() {
        pedir(HttpMethod.GET, "/api/productos/AHO-01", "Bearer " + TokensDePrueba.token("GERENTE"))
                .expectStatus().isForbidden()
                .expectBody().jsonPath("$.codigo").isEqualTo("SIN_PERMISO");
        assertThat(PETICIONES.get()).isZero();
    }

    @Test
    void elRechazoLlevaLaCorrelacionQueEntra() {
        cliente.get().uri("/api/productos/AHO-01")
                .header("X-Correlation-Id", "corr-rechazo-01")
                .exchange()
                .expectStatus().isUnauthorized()
                .expectBody().jsonPath("$.correlationId").isEqualTo("corr-rechazo-01");
    }

    @Test
    void conVariosRolesAlcanzaElQuePermiteLaRuta() {
        pedir(HttpMethod.POST, "/api/productos", "Bearer " + TokensDePrueba.token("CLIENTE", "ADMINISTRADOR"))
                .expectStatus().isOk();
        assertThat(PETICIONES.get()).isEqualTo(1);
    }

    @Test
    void unaRutaSinReglaEnLaMatrizSeRechaza() {
        pedir(HttpMethod.PATCH, "/api/productos/AHO-01", "Bearer " + TokensDePrueba.token("ADMINISTRADOR"))
                .expectStatus().isForbidden()
                .expectBody().jsonPath("$.codigo").isEqualTo("SIN_PERMISO");
        assertThat(PETICIONES.get()).isZero();
    }

    @Test
    void elHealthRespondeSinToken() {
        cliente.get().uri("/actuator/health").exchange()
                .expectStatus().isOk()
                .expectBody().jsonPath("$.status").isEqualTo("UP");
    }

    /** Las nueve rutas de §5 por cada rol: 27 combinaciones. */
    static Stream<Arguments> matriz() {
        return Stream.of(
                // 1. POST /api/productos · ADMINISTRADOR
                Arguments.of(HttpMethod.POST, "/api/productos", "ADMINISTRADOR", true),
                Arguments.of(HttpMethod.POST, "/api/productos", "ASESOR", false),
                Arguments.of(HttpMethod.POST, "/api/productos", "CLIENTE", false),
                // 2. GET /api/productos/{codigo} · ADMINISTRADOR, ASESOR y CLIENTE
                Arguments.of(HttpMethod.GET, "/api/productos/AHO-01", "ADMINISTRADOR", true),
                Arguments.of(HttpMethod.GET, "/api/productos/AHO-01", "ASESOR", true),
                Arguments.of(HttpMethod.GET, "/api/productos/AHO-01", "CLIENTE", true),
                // 3. GET /api/productos · ADMINISTRADOR y CLIENTE
                Arguments.of(HttpMethod.GET, "/api/productos", "ADMINISTRADOR", true),
                Arguments.of(HttpMethod.GET, "/api/productos", "ASESOR", false),
                Arguments.of(HttpMethod.GET, "/api/productos", "CLIENTE", true),
                // 4. PUT /api/productos/{codigo} · ADMINISTRADOR
                Arguments.of(HttpMethod.PUT, "/api/productos/AHO-01", "ADMINISTRADOR", true),
                Arguments.of(HttpMethod.PUT, "/api/productos/AHO-01", "ASESOR", false),
                Arguments.of(HttpMethod.PUT, "/api/productos/AHO-01", "CLIENTE", false),
                // 5. DELETE /api/productos/{codigo} · ADMINISTRADOR
                Arguments.of(HttpMethod.DELETE, "/api/productos/AHO-01", "ADMINISTRADOR", true),
                Arguments.of(HttpMethod.DELETE, "/api/productos/AHO-01", "ASESOR", false),
                Arguments.of(HttpMethod.DELETE, "/api/productos/AHO-01", "CLIENTE", false),
                // 6. POST /api/solicitudes · CLIENTE
                Arguments.of(HttpMethod.POST, "/api/solicitudes", "ADMINISTRADOR", false),
                Arguments.of(HttpMethod.POST, "/api/solicitudes", "ASESOR", false),
                Arguments.of(HttpMethod.POST, "/api/solicitudes", "CLIENTE", true),
                // 7. POST /api/solicitudes/{id}/aprobacion · ASESOR
                Arguments.of(HttpMethod.POST, "/api/solicitudes/" + ID_SOLICITUD + "/aprobacion", "ADMINISTRADOR", false),
                Arguments.of(HttpMethod.POST, "/api/solicitudes/" + ID_SOLICITUD + "/aprobacion", "ASESOR", true),
                Arguments.of(HttpMethod.POST, "/api/solicitudes/" + ID_SOLICITUD + "/aprobacion", "CLIENTE", false),
                // 8. GET /api/solicitudes/{id} · ASESOR y CLIENTE
                Arguments.of(HttpMethod.GET, "/api/solicitudes/" + ID_SOLICITUD, "ADMINISTRADOR", false),
                Arguments.of(HttpMethod.GET, "/api/solicitudes/" + ID_SOLICITUD, "ASESOR", true),
                Arguments.of(HttpMethod.GET, "/api/solicitudes/" + ID_SOLICITUD, "CLIENTE", true),
                // 9. GET /api/solicitudes?documento=... · ASESOR y CLIENTE
                Arguments.of(HttpMethod.GET, "/api/solicitudes?documento=1032456789", "ADMINISTRADOR", false),
                Arguments.of(HttpMethod.GET, "/api/solicitudes?documento=1032456789", "ASESOR", true),
                Arguments.of(HttpMethod.GET, "/api/solicitudes?documento=1032456789", "CLIENTE", true));
    }

    @ParameterizedTest(name = "{0} {1} con rol {2} -> pasa={3}")
    @MethodSource("matriz")
    void laMatrizDeRolesDeLaSeccion5SeCumpleEnElGateway(HttpMethod metodo, String ruta, String rol, boolean pasa) {
        WebTestClient.ResponseSpec respuesta = pedir(metodo, ruta, "Bearer " + TokensDePrueba.token(rol));
        if (pasa) {
            respuesta.expectStatus().isOk();
            assertThat(PETICIONES.get()).as("la peticion llego al servicio").isEqualTo(1);
        } else {
            respuesta.expectStatus().isForbidden()
                    .expectBody().jsonPath("$.codigo").isEqualTo("SIN_PERMISO");
            assertThat(PETICIONES.get()).as("la peticion no llego al servicio").isZero();
        }
    }
}
