package com.banca.tecnica.solicitudes.infrastructure.messaging;

import com.banca.tecnica.solicitudes.SolicitudesApplication;
import com.banca.tecnica.solicitudes.application.IdempotenciaStore;
import com.banca.tecnica.solicitudes.domain.model.CrearSolicitudCmd;
import com.banca.tecnica.solicitudes.domain.model.EstadoSolicitud;
import com.banca.tecnica.solicitudes.domain.model.Moneda;
import com.banca.tecnica.solicitudes.domain.model.MotivoRechazo;
import com.banca.tecnica.solicitudes.domain.model.ProductoConsultado;
import com.banca.tecnica.solicitudes.domain.model.Solicitud;
import com.banca.tecnica.solicitudes.domain.port.in.GestionSolicitudesUseCase;
import com.banca.tecnica.solicitudes.domain.port.out.SolicitudRepository;
import com.banca.tecnica.solicitudes.infrastructure.persistence.EventoProcesado;
import com.banca.tecnica.solicitudes.infrastructure.persistence.EventoProcesadoRepository;
import com.banca.tecnica.solicitudes.infrastructure.persistence.SolicitudJpaRepository;
import com.fasterxml.jackson.databind.ObjectMapper;
import com.github.dockerjava.api.model.PortBinding;
import org.apache.kafka.clients.admin.NewTopic;
import org.apache.kafka.clients.producer.KafkaProducer;
import org.apache.kafka.clients.producer.ProducerConfig;
import org.apache.kafka.clients.producer.ProducerRecord;
import org.apache.kafka.common.serialization.StringSerializer;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;
import org.slf4j.MDC;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.boot.test.context.TestConfiguration;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Import;
import org.springframework.kafka.config.TopicBuilder;
import org.springframework.test.context.DynamicPropertyRegistry;
import org.springframework.test.context.DynamicPropertySource;
import org.springframework.transaction.PlatformTransactionManager;
import org.springframework.transaction.support.TransactionTemplate;
import org.testcontainers.containers.GenericContainer;
import org.testcontainers.containers.PostgreSQLContainer;
import org.testcontainers.containers.wait.strategy.Wait;
import org.testcontainers.junit.jupiter.Container;
import org.testcontainers.junit.jupiter.Testcontainers;
import org.testcontainers.utility.DockerImageName;

import java.io.IOException;
import java.io.UncheckedIOException;
import java.math.BigDecimal;
import java.net.ServerSocket;
import java.time.Duration;
import java.time.Instant;
import java.time.temporal.ChronoUnit;
import java.util.LinkedHashMap;
import java.util.Map;
import java.util.Properties;
import java.util.UUID;
import java.util.concurrent.TimeUnit;
import java.util.function.BooleanSupplier;

import static org.assertj.core.api.Assertions.assertThat;
import static org.assertj.core.api.Assertions.assertThatThrownBy;
import static org.assertj.core.api.Assertions.within;
import static org.awaitility.Awaitility.await;

/**
 * Prueba de integración del consumo de {@code ProductoDesactivado} (F9-T5, §7.3, §9, §12.2,
 * COM-02, PA-04, PA-09): el contexto completo de {@link SolicitudesApplication} con
 * PostgreSQL 16 y un broker {@code apache/kafka:3.9.0} en KRaft, los dos con Testcontainers.
 *
 * <p>Es el primer arranque real del contexto de ms-solicitudes: Flyway migra la base,
 * Hibernate valida el mapeo ({@code ddl-auto: validate}), el listener escucha
 * {@code productos.eventos} en el grupo {@code ms-solicitudes} y el topic lo crea el bean
 * {@code NewTopic} de la configuración de prueba (el broker arranca con
 * {@code auto.create.topics.enable=false}, igual que el compose).</p>
 *
 * <p>Los mensajes se publican como texto plano con un productor de Kafka propio, sin cabeceras
 * de tipo y con {@code ocurridoEn} en ISO-8601: es exactamente lo que publica ms-productos
 * (§9). Así se comprueba de una vez que el {@code JsonDeserializer} del YAML deserializa ese
 * JSON al record {@link EventoProductoDesactivado}.</p>
 */
@Testcontainers
@SpringBootTest(classes = SolicitudesApplication.class)
@Import(ProductoDesactivadoListenerIT.TopicoDePrueba.class)
class ProductoDesactivadoListenerIT {

    private static final String TOPIC = "productos.eventos";

    /** Puerto del host que se publica para el broker; se elige uno libre en cada ejecución. */
    private static final int PUERTO_KAFKA = puertoLibre();

    @Container
    static final PostgreSQLContainer<?> POSTGRES = new PostgreSQLContainer<>("postgres:16-alpine");

    /**
     * Broker {@code apache/kafka:3.9.0} en KRaft con las variables de §14.1. No se usa
     * {@code org.testcontainers.kafka.KafkaContainer}: su guion omite CONTROLLER en
     * {@code advertised.listeners} y Kafka 3.9 no arranca (lección 29 del README de contexto).
     */
    @Container
    static final GenericContainer<?> KAFKA = new GenericContainer<>(DockerImageName.parse("apache/kafka:3.9.0"))
            .withExposedPorts(9092)
            .withCreateContainerCmdModifier(comando -> comando.getHostConfig()
                    .withPortBindings(PortBinding.parse(PUERTO_KAFKA + ":9092")))
            .withEnv("CLUSTER_ID", "4L6g3nShT-eMCtK--X86sw")
            .withEnv("KAFKA_NODE_ID", "1")
            .withEnv("KAFKA_PROCESS_ROLES", "broker,controller")
            .withEnv("KAFKA_LISTENERS", "PLAINTEXT://0.0.0.0:9092,CONTROLLER://0.0.0.0:9094")
            .withEnv("KAFKA_ADVERTISED_LISTENERS",
                    "PLAINTEXT://localhost:" + PUERTO_KAFKA + ",CONTROLLER://localhost:9094")
            .withEnv("KAFKA_LISTENER_SECURITY_PROTOCOL_MAP", "PLAINTEXT:PLAINTEXT,CONTROLLER:PLAINTEXT")
            .withEnv("KAFKA_INTER_BROKER_LISTENER_NAME", "PLAINTEXT")
            .withEnv("KAFKA_CONTROLLER_LISTENER_NAMES", "CONTROLLER")
            .withEnv("KAFKA_CONTROLLER_QUORUM_VOTERS", "1@localhost:9094")
            .withEnv("KAFKA_OFFSETS_TOPIC_REPLICATION_FACTOR", "1")
            .withEnv("KAFKA_TRANSACTION_STATE_LOG_REPLICATION_FACTOR", "1")
            .withEnv("KAFKA_TRANSACTION_STATE_LOG_MIN_ISR", "1")
            .withEnv("KAFKA_GROUP_INITIAL_REBALANCE_DELAY_MS", "0")
            .withEnv("KAFKA_AUTO_CREATE_TOPICS_ENABLE", "false")
            .waitingFor(Wait.forLogMessage(".*Kafka Server started.*", 1).withStartupTimeout(Duration.ofSeconds(90)));

    private static int puertoLibre() {
        try (ServerSocket socket = new ServerSocket(0)) {
            return socket.getLocalPort();
        } catch (IOException e) {
            throw new UncheckedIOException("No hay un puerto libre para Kafka", e);
        }
    }

    private static String bootstrapServers() {
        return "localhost:" + PUERTO_KAFKA;
    }

    @DynamicPropertySource
    static void propiedades(DynamicPropertyRegistry registro) {
        registro.add("spring.datasource.url", POSTGRES::getJdbcUrl);
        registro.add("spring.datasource.username", POSTGRES::getUsername);
        registro.add("spring.datasource.password", POSTGRES::getPassword);
        registro.add("spring.kafka.bootstrap-servers", ProductoDesactivadoListenerIT::bootstrapServers);
        registro.add("jwt.secret", () -> "secreto-de-prueba-para-hs256-banco-tecnica-2026");
        registro.add("jwt.issuer", () -> "banco-tecnica-pruebas");
    }

    /**
     * El topic lo crea el bean NewTopic vía KafkaAdmin, como en ms-productos (§9). Se importa
     * explícitamente en la clase de prueba porque el test declara
     * {@code classes = SolicitudesApplication.class}.
     */
    @TestConfiguration
    static class TopicoDePrueba {

        @Bean
        NewTopic productosEventos(@Value("${productos.eventos.topic}") String topic) {
            return TopicBuilder.name(topic).partitions(1).replicas(1).build();
        }
    }

    @Autowired
    private SolicitudRepository repositorio;

    @Autowired
    private SolicitudJpaRepository jpaSolicitudes;

    @Autowired
    private EventoProcesadoRepository eventos;

    @Autowired
    private GestionSolicitudesUseCase casoUso;

    @Autowired
    private IdempotenciaStore idempotencia;

    @Autowired
    private ProductoDesactivadoListener listener;

    @Autowired
    private PlatformTransactionManager transacciones;

    @BeforeEach
    void limpiar() {
        eventos.deleteAll();
        jpaSolicitudes.deleteAll();
    }

    // ---------------------------------------------------------------- utilidades

    private static Solicitud nueva(String documento, String codigo) {
        ProductoConsultado instantanea = new ProductoConsultado(codigo, "Producto " + codigo, "COP",
                new BigDecimal("50000.00"), new BigDecimal("4.25"), true);
        return Solicitud.crear(new CrearSolicitudCmd(documento, codigo, new BigDecimal("100000.00"), Moneda.COP),
                instantanea);
    }

    /** Publica el evento como lo publica ms-productos: clave codigoProducto y JSON de cuatro campos. */
    private static void publicar(EventoProductoDesactivado evento) throws Exception {
        Map<String, Object> cuerpo = new LinkedHashMap<>();
        cuerpo.put("id", evento.id().toString());
        cuerpo.put("codigoProducto", evento.codigoProducto());
        cuerpo.put("ocurridoEn", evento.ocurridoEn().toString());
        cuerpo.put("correlationId", evento.correlationId());
        String json = new ObjectMapper().writeValueAsString(cuerpo);

        Properties propiedades = new Properties();
        propiedades.put(ProducerConfig.BOOTSTRAP_SERVERS_CONFIG, bootstrapServers());
        propiedades.put(ProducerConfig.KEY_SERIALIZER_CLASS_CONFIG, StringSerializer.class);
        propiedades.put(ProducerConfig.VALUE_SERIALIZER_CLASS_CONFIG, StringSerializer.class);
        try (KafkaProducer<String, String> productor = new KafkaProducer<>(propiedades)) {
            productor.send(new ProducerRecord<>(TOPIC, evento.codigoProducto(), json)).get(20, TimeUnit.SECONDS);
        }
    }

    private void esperar(String descripcion, BooleanSupplier condicion) {
        await().alias(descripcion)
                .atMost(Duration.ofSeconds(45))
                .pollInterval(Duration.ofMillis(250))
                .until(condicion::getAsBoolean);
    }

    private EstadoSolicitud estadoDe(UUID id) {
        return repositorio.buscarPorId(id).orElseThrow().estado();
    }

    // ---------------------------------------------------------------- consumo del evento

    @Test
    @DisplayName("un ProductoDesactivado del topic rechaza las PENDIENTE del código con PRODUCTO_DESACTIVADO y deja intacto lo demás")
    void unEventoRechazaLasPendientesDelProducto() throws Exception {
        Solicitud pendienteUno = repositorio.guardar(nueva("CLI0001", "AHO-01"));
        Solicitud pendienteDos = repositorio.guardar(nueva("CLI0002", "AHO-01"));

        // una APROBADA de verdad: nace PENDIENTE, se guarda y luego la aprueba el asesor (version 1)
        Solicitud aprobada = repositorio.guardar(nueva("CLI0003", "AHO-01"));
        Solicitud copiaAprobada = repositorio.buscarPorId(aprobada.id()).orElseThrow();
        copiaAprobada.aprobar("asesor-01");
        aprobada = repositorio.guardar(copiaAprobada);
        assertThat(aprobada.version()).isEqualTo(1);

        // una RECHAZADA al crear por reglas de negocio (version 0, motivo propio)
        Solicitud rechazada = nueva("CLI0004", "AHO-01");
        rechazada.rechazar(MotivoRechazo.MONEDA_NO_COINCIDE);
        rechazada = repositorio.guardar(rechazada);

        Solicitud otroProducto = repositorio.guardar(nueva("CLI0001", "CDT-01"));

        UUID eventoId = UUID.randomUUID();
        publicar(new EventoProductoDesactivado(eventoId, "AHO-01", Instant.now(), "corr-it-01"));

        esperar("el listener rechaza las dos PENDIENTE de AHO-01", () ->
                estadoDe(pendienteUno.id()) == EstadoSolicitud.RECHAZADA
                        && estadoDe(pendienteDos.id()) == EstadoSolicitud.RECHAZADA);

        for (Solicitud pendiente : new Solicitud[]{pendienteUno, pendienteDos}) {
            Solicitud enBase = repositorio.buscarPorId(pendiente.id()).orElseThrow();
            assertThat(enBase.estado()).isEqualTo(EstadoSolicitud.RECHAZADA);
            assertThat(enBase.motivoRechazo()).isEqualTo(MotivoRechazo.PRODUCTO_DESACTIVADO);
            assertThat(enBase.version()).isEqualTo(1);
            assertThat(enBase.producto()).isNotNull();
        }

        // lo ya cerrado no se toca
        Solicitud aprobadaEnBase = repositorio.buscarPorId(aprobada.id()).orElseThrow();
        assertThat(aprobadaEnBase.estado()).isEqualTo(EstadoSolicitud.APROBADA);
        assertThat(aprobadaEnBase.motivoRechazo()).isNull();
        assertThat(aprobadaEnBase.version()).isEqualTo(1);

        Solicitud rechazadaEnBase = repositorio.buscarPorId(rechazada.id()).orElseThrow();
        assertThat(rechazadaEnBase.estado()).isEqualTo(EstadoSolicitud.RECHAZADA);
        assertThat(rechazadaEnBase.motivoRechazo()).isEqualTo(MotivoRechazo.MONEDA_NO_COINCIDE);
        assertThat(rechazadaEnBase.version()).isZero();

        // las PENDIENTE de otro producto siguen PENDIENTE
        assertThat(estadoDe(otroProducto.id())).isEqualTo(EstadoSolicitud.PENDIENTE);

        // el evento quedó registrado una sola vez; el mensaje trae un solo UUID (id del
        // producto desactivado), así que evento_id y producto_id son el mismo valor
        assertThat(eventos.count()).isEqualTo(1);
        EventoProcesado fila = eventos.findById(eventoId).orElseThrow();
        assertThat(fila.getProductoId()).isEqualTo(eventoId);
    }

    @Test
    @DisplayName("el reenvío del mismo evento no cambia nada: una sola fila en evento_procesado y las solicitudes siguen con version 1")
    void reenvioDelMismoEventoNoCambiaNada() throws Exception {
        Solicitud pendiente = repositorio.guardar(nueva("CLI0010", "AHO-02"));
        Solicitud marcador = repositorio.guardar(nueva("CLI0011", "CDT-02"));

        EventoProductoDesactivado evento = new EventoProductoDesactivado(
                UUID.randomUUID(), "AHO-02", Instant.now(), "corr-it-02");
        publicar(evento);
        esperar("el listener rechaza la PENDIENTE de AHO-02", () ->
                estadoDe(pendiente.id()) == EstadoSolicitud.RECHAZADA);

        Solicitud trasPrimera = repositorio.buscarPorId(pendiente.id()).orElseThrow();
        EventoProcesado fila = eventos.findById(evento.id()).orElseThrow();
        assertThat(trasPrimera.version()).isEqualTo(1);

        // reenvío del mismo evento y, detrás, un evento marcador de otro producto: como el topic
        // tiene una sola partición y los dos van con el mismo productor, cuando el marcador se
        // vea aplicado el reenvío ya se consumió y su rechazo no hizo nada
        publicar(evento);
        publicar(new EventoProductoDesactivado(UUID.randomUUID(), "CDT-02", Instant.now(), "corr-it-03"));
        esperar("el listener aplica el evento marcador de CDT-02", () ->
                estadoDe(marcador.id()) == EstadoSolicitud.RECHAZADA);

        Solicitud trasReenvio = repositorio.buscarPorId(pendiente.id()).orElseThrow();
        assertThat(trasReenvio.estado()).isEqualTo(EstadoSolicitud.RECHAZADA);
        assertThat(trasReenvio.motivoRechazo()).isEqualTo(MotivoRechazo.PRODUCTO_DESACTIVADO);
        assertThat(trasReenvio.version()).isEqualTo(1);
        assertThat(trasReenvio.actualizadoEn()).isCloseTo(trasPrimera.actualizadoEn(), within(1, ChronoUnit.MICROS));

        assertThat(eventos.count()).isEqualTo(2);
        EventoProcesado filaTrasReenvio = eventos.findById(evento.id()).orElseThrow();
        assertThat(filaTrasReenvio.getProductoId()).isEqualTo(fila.getProductoId());
        assertThat(filaTrasReenvio.getProcesadoEn()).isCloseTo(fila.getProcesadoEn(), within(1, ChronoUnit.MICROS));
    }

    // ---------------------------------------------------------------- atomicidad y MDC

    @Test
    @DisplayName("si la acción falla no se confirma ni el INSERT en evento_procesado ni el UPDATE de las pendientes")
    void siLaAccionFallaNoSeConfirmaNada() {
        Solicitud pendiente = repositorio.guardar(nueva("CLI0020", "AHO-03"));
        UUID eventoId = UUID.randomUUID();
        UUID productoId = UUID.randomUUID();

        TransactionTemplate tx = new TransactionTemplate(transacciones);
        assertThatThrownBy(() -> tx.executeWithoutResult(estado -> idempotencia.procesarUnaVez(eventoId, productoId, () -> {
            casoUso.rechazarPendientes("AHO-03", eventoId);
            throw new IllegalStateException("fallo simulado después del UPDATE");
        }))).isInstanceOf(IllegalStateException.class);

        assertThat(eventos.count()).isZero();
        Solicitud enBase = repositorio.buscarPorId(pendiente.id()).orElseThrow();
        assertThat(enBase.estado()).isEqualTo(EstadoSolicitud.PENDIENTE);
        assertThat(enBase.motivoRechazo()).isNull();
        assertThat(enBase.version()).isZero();
    }

    @Test
    @DisplayName("llamado directamente, el listener rechaza, registra el evento y deja el correlationId fuera del MDC")
    void listenerDirectoDejaElMdcLimpio() {
        Solicitud pendiente = repositorio.guardar(nueva("CLI0021", "AHO-04"));
        UUID eventoId = UUID.randomUUID();
        MDC.put("correlationId", "corr-anterior");
        try {
            listener.onProductoDesactivado(new EventoProductoDesactivado(
                    eventoId, "AHO-04", Instant.now(), "corr-directo-04"));

            assertThat(MDC.get("correlationId")).isNull();
            assertThat(eventos.findById(eventoId)).isPresent();
            Solicitud enBase = repositorio.buscarPorId(pendiente.id()).orElseThrow();
            assertThat(enBase.estado()).isEqualTo(EstadoSolicitud.RECHAZADA);
            assertThat(enBase.motivoRechazo()).isEqualTo(MotivoRechazo.PRODUCTO_DESACTIVADO);
        } finally {
            MDC.clear();
        }
    }
}
