package com.banca.tecnica.productos.infrastructure.messaging;

import com.banca.tecnica.productos.application.GestionProductosServicio;
import com.banca.tecnica.productos.domain.model.EstadoProducto;
import com.banca.tecnica.productos.domain.model.Moneda;
import com.banca.tecnica.productos.domain.model.Producto;
import com.banca.tecnica.productos.domain.model.RegistrarProductoCmd;
import com.banca.tecnica.productos.domain.model.TipoProducto;
import com.banca.tecnica.productos.domain.port.in.GestionProductosUseCase;
import com.banca.tecnica.productos.domain.port.out.Evento;
import com.banca.tecnica.productos.domain.port.out.ProductoEventoPublisher;
import com.banca.tecnica.productos.domain.port.out.ProductoRepository;
import com.fasterxml.jackson.core.type.TypeReference;
import com.fasterxml.jackson.databind.ObjectMapper;
import com.github.dockerjava.api.model.PortBinding;
import org.apache.kafka.clients.consumer.ConsumerConfig;
import org.apache.kafka.clients.consumer.ConsumerRecord;
import org.apache.kafka.clients.consumer.ConsumerRecords;
import org.apache.kafka.clients.consumer.KafkaConsumer;
import org.apache.kafka.common.serialization.StringDeserializer;
import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;
import org.slf4j.MDC;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.SpringBootConfiguration;
import org.springframework.boot.autoconfigure.EnableAutoConfiguration;
import org.springframework.boot.autoconfigure.flyway.FlywayAutoConfiguration;
import org.springframework.boot.autoconfigure.jdbc.DataSourceAutoConfiguration;
import org.springframework.boot.autoconfigure.orm.jpa.HibernateJpaAutoConfiguration;
import org.springframework.boot.autoconfigure.security.servlet.SecurityAutoConfiguration;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Import;
import org.springframework.test.context.DynamicPropertyRegistry;
import org.springframework.test.context.DynamicPropertySource;
import org.springframework.test.context.bean.override.mockito.MockitoBean;
import org.springframework.transaction.PlatformTransactionManager;
import org.springframework.transaction.TransactionDefinition;
import org.springframework.transaction.support.AbstractPlatformTransactionManager;
import org.springframework.transaction.support.DefaultTransactionStatus;
import org.testcontainers.containers.GenericContainer;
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
import java.util.ArrayList;
import java.util.List;
import java.util.Map;
import java.util.Optional;
import java.util.UUID;

import static org.assertj.core.api.Assertions.assertThat;
import static org.mockito.ArgumentMatchers.any;
import static org.mockito.Mockito.never;
import static org.mockito.Mockito.verify;
import static org.mockito.Mockito.when;

/**
 * Prueba del publicador con Kafka real (F4-T5, §12.1, COM-02, PA-09). Un broker
 * {@code apache/kafka} en KRaft con Testcontainers; el topic {@code productos.eventos} lo
 * crea el bean {@code NewTopic} de {@link KafkaTopicoConfig} al arrancar el contexto.
 *
 * <p>Se comprueba el contrato del mensaje: clave {@code codigoProducto} y JSON con los
 * cuatro campos. También el camino completo del servicio: al desactivar un producto
 * activo el aviso sale tras el commit, y un producto ya INACTIVO no publica nada.</p>
 */
@Testcontainers
@SpringBootTest(classes = KafkaEventoPublisherIT.Configuracion.class, properties = "spring.main.web-application-type=none")
class KafkaEventoPublisherIT {

    private static final String TOPIC = "productos.eventos";
    private static final String GRUPO = "it-productos-";

    /** Puerto del host que se publica para el broker; se elige uno libre en cada ejecución. */
    private static final int PUERTO_KAFKA = puertoLibre();

    /**
     * Broker {@code apache/kafka:3.9.0} en KRaft con las mismas variables que el compose de §14.1.
     * No se usa {@code org.testcontainers.kafka.KafkaContainer}: su guion de arranque anuncia
     * PLAINTEXT y BROKER pero omite CONTROLLER en {@code advertised.listeners}, y Kafka 3.9 se niega
     * a arrancar con "advertised.listeners cannot use the nonroutable meta-address 0.0.0.0"
     * (sale con código 1). Aquí se anuncian los dos listeners con un host enrutable.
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

    /** Dirección del broker tal como la ve el host: el puerto publicado del contenedor. */
    static String bootstrapServers() {
        return "localhost:" + PUERTO_KAFKA;
    }

    @DynamicPropertySource
    static void kafka(DynamicPropertyRegistry registro) {
        registro.add("spring.kafka.bootstrap-servers", KafkaEventoPublisherIT::bootstrapServers);
    }

    @SpringBootConfiguration
    @EnableAutoConfiguration(exclude = {
            DataSourceAutoConfiguration.class,
            HibernateJpaAutoConfiguration.class,
            FlywayAutoConfiguration.class,
            SecurityAutoConfiguration.class
    })
    @Import({KafkaEventoPublisher.class, KafkaTopicoConfig.class, GestionProductosServicio.class})
    static class Configuracion {

        /**
         * Gestor de transacciones de mentira: basta para que {@code @Transactional} abra y
         * confirme una transacción y se dispare el {@code afterCommit} del publicador, sin base.
         */
        @Bean
        PlatformTransactionManager transactionManager() {
            return new AbstractPlatformTransactionManager() {
                @Override
                protected Object doGetTransaction() {
                    return new Object();
                }

                @Override
                protected void doBegin(Object transaccion, TransactionDefinition definicion) {
                }

                @Override
                protected void doCommit(DefaultTransactionStatus estado) {
                }

                @Override
                protected void doRollback(DefaultTransactionStatus estado) {
                }
            };
        }
    }

    @Autowired
    private ProductoEventoPublisher publicador;

    @Autowired
    private GestionProductosUseCase servicio;

    @MockitoBean
    private ProductoRepository repositorio;

    // ---------------------------------------------------------------- utilidades

    private static Producto producto(String codigo, EstadoProducto estado) {
        return Producto.registrar(new RegistrarProductoCmd(codigo, "Producto " + codigo, TipoProducto.CUENTA_AHORROS,
                "Descripción de " + codigo, new BigDecimal("4.25"), new BigDecimal("50000.00"), Moneda.COP, estado));
    }

    /** Se suscribe al topic y junta los registros de la clave indicada hasta que llega o vence el plazo. */
    private List<ConsumerRecord<String, String>> leer(String clave, Duration plazo) {
        List<ConsumerRecord<String, String>> encontrados = new ArrayList<>();
        Map<String, Object> propiedades = Map.of(
                ConsumerConfig.BOOTSTRAP_SERVERS_CONFIG, bootstrapServers(),
                ConsumerConfig.GROUP_ID_CONFIG, GRUPO + UUID.randomUUID(),
                ConsumerConfig.AUTO_OFFSET_RESET_CONFIG, "earliest",
                ConsumerConfig.KEY_DESERIALIZER_CLASS_CONFIG, StringDeserializer.class,
                ConsumerConfig.VALUE_DESERIALIZER_CLASS_CONFIG, StringDeserializer.class);
        try (KafkaConsumer<String, String> consumidor = new KafkaConsumer<>(propiedades)) {
            consumidor.subscribe(List.of(TOPIC));
            long limite = System.currentTimeMillis() + plazo.toMillis();
            while (encontrados.isEmpty() && System.currentTimeMillis() < limite) {
                ConsumerRecords<String, String> registros = consumidor.poll(Duration.ofMillis(300));
                for (ConsumerRecord<String, String> registro : registros) {
                    if (clave.equals(registro.key())) {
                        encontrados.add(registro);
                    }
                }
            }
        }
        return encontrados;
    }

    // ---------------------------------------------------------------- casos

    @Test
    @DisplayName("el mensaje llega al topic con la clave codigoProducto y el JSON de los cuatro campos")
    void publicaEventoConLosCuatroCamposYLaClave() throws Exception {
        Evento evento = new Evento(UUID.randomUUID(), "AHO-01", Instant.now(), "corr-kafka-01");

        publicador.publicar(evento);

        List<ConsumerRecord<String, String>> registros = leer("AHO-01", Duration.ofSeconds(30));
        assertThat(registros).hasSize(1);
        ConsumerRecord<String, String> registro = registros.get(0);
        assertThat(registro.topic()).isEqualTo(TOPIC);
        assertThat(registro.key()).isEqualTo("AHO-01");

        Map<String, Object> json = new ObjectMapper().readValue(registro.value(), new TypeReference<>() {
        });
        assertThat(json).containsOnlyKeys("id", "codigoProducto", "ocurridoEn", "correlationId");
        assertThat(json.get("id")).isEqualTo(evento.id().toString());
        assertThat(json.get("codigoProducto")).isEqualTo("AHO-01");
        // ocurridoEn viaja como texto ISO-8601 (§9) y no como número epoch: se parsea y da el mismo instante
        assertThat(json.get("ocurridoEn")).isInstanceOf(String.class);
        assertThat(Instant.parse((String) json.get("ocurridoEn"))).isEqualTo(evento.ocurridoEn());
        assertThat(json.get("correlationId")).isEqualTo("corr-kafka-01");
    }

    @Test
    @DisplayName("desactivar un producto activo publica tras el commit el aviso con el correlationId del MDC")
    void desactivarProductoActivoPublicaTrasElCommit() throws Exception {
        Producto activo = producto("AHO-07", EstadoProducto.ACTIVO);
        when(repositorio.buscar("AHO-07")).thenReturn(Optional.of(activo));
        when(repositorio.guardar(any(Producto.class))).thenAnswer(invocacion -> invocacion.getArgument(0));
        MDC.put("correlationId", "corr-servicio-07");
        try {
            servicio.desactivar("AHO-07");
        } finally {
            MDC.remove("correlationId");
        }

        assertThat(activo.estaActivo()).isFalse();
        verify(repositorio).guardar(activo);

        List<ConsumerRecord<String, String>> registros = leer("AHO-07", Duration.ofSeconds(30));
        assertThat(registros).hasSize(1);
        Map<String, Object> json = new ObjectMapper().readValue(registros.get(0).value(), new TypeReference<>() {
        });
        assertThat(json.get("id")).isEqualTo(activo.id().toString());
        assertThat(json.get("codigoProducto")).isEqualTo("AHO-07");
        assertThat(json.get("correlationId")).isEqualTo("corr-servicio-07");
    }

    @Test
    @DisplayName("desactivar un producto que ya está INACTIVO no publica nada")
    void desactivarProductoInactivoNoPublica() {
        Producto inactivo = producto("AHO-08", EstadoProducto.INACTIVO);
        when(repositorio.buscar("AHO-08")).thenReturn(Optional.of(inactivo));

        servicio.desactivar("AHO-08");

        verify(repositorio, never()).guardar(any(Producto.class));
        assertThat(leer("AHO-08", Duration.ofSeconds(4))).isEmpty();
    }

    @Test
    @DisplayName("el topic productos.eventos existe con una partición, creado por el bean NewTopic")
    void topicCreadoPorNewTopic() {
        Map<String, Object> propiedades = Map.of(
                ConsumerConfig.BOOTSTRAP_SERVERS_CONFIG, bootstrapServers(),
                ConsumerConfig.KEY_DESERIALIZER_CLASS_CONFIG, StringDeserializer.class,
                ConsumerConfig.VALUE_DESERIALIZER_CLASS_CONFIG, StringDeserializer.class);
        try (KafkaConsumer<String, String> consumidor = new KafkaConsumer<>(propiedades)) {
            assertThat(consumidor.partitionsFor(TOPIC)).hasSize(1);
        }
        KafkaTopicoConfig configuracion = new KafkaTopicoConfig();
        assertThat(configuracion.productosEventos(TOPIC).name()).isEqualTo(TOPIC);
        assertThat(configuracion.productosEventos(TOPIC).numPartitions()).isEqualTo(1);
        assertThat(configuracion.productosEventos(TOPIC).replicationFactor()).isEqualTo((short) 1);
    }
}
