package com.banca.tecnica.solicitudes.infrastructure.persistence;

import com.banca.tecnica.solicitudes.domain.exception.SolicitudPendienteDuplicadaException;
import com.banca.tecnica.solicitudes.domain.model.CodigoProducto;
import com.banca.tecnica.solicitudes.domain.model.CrearSolicitudCmd;
import com.banca.tecnica.solicitudes.domain.model.DocumentoCliente;
import com.banca.tecnica.solicitudes.domain.model.EstadoSolicitud;
import com.banca.tecnica.solicitudes.domain.model.Moneda;
import com.banca.tecnica.solicitudes.domain.model.Monto;
import com.banca.tecnica.solicitudes.domain.model.MotivoRechazo;
import com.banca.tecnica.solicitudes.domain.model.ProductoConsultado;
import com.banca.tecnica.solicitudes.domain.model.Solicitud;
import com.banca.tecnica.solicitudes.domain.port.out.SolicitudRepository;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.SpringBootConfiguration;
import org.springframework.boot.autoconfigure.EnableAutoConfiguration;
import org.springframework.boot.autoconfigure.domain.EntityScan;
import org.springframework.boot.test.autoconfigure.jdbc.AutoConfigureTestDatabase;
import org.springframework.boot.test.autoconfigure.orm.jpa.DataJpaTest;
import org.springframework.context.annotation.Import;
import org.springframework.dao.DataIntegrityViolationException;
import org.springframework.data.domain.Page;
import org.springframework.data.domain.PageRequest;
import org.springframework.data.domain.Sort;
import org.springframework.data.jpa.repository.config.EnableJpaRepositories;
import org.springframework.http.HttpStatus;
import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.orm.ObjectOptimisticLockingFailureException;
import org.springframework.test.context.DynamicPropertyRegistry;
import org.springframework.test.context.DynamicPropertySource;
import org.springframework.transaction.PlatformTransactionManager;
import org.springframework.transaction.annotation.Propagation;
import org.springframework.transaction.annotation.Transactional;
import org.springframework.transaction.support.TransactionTemplate;
import org.testcontainers.containers.PostgreSQLContainer;
import org.testcontainers.junit.jupiter.Container;
import org.testcontainers.junit.jupiter.Testcontainers;

import java.math.BigDecimal;
import java.time.Instant;
import java.time.temporal.ChronoUnit;
import java.util.List;
import java.util.Map;
import java.util.Optional;
import java.util.UUID;

import static org.assertj.core.api.Assertions.assertThat;
import static org.assertj.core.api.Assertions.assertThatThrownBy;
import static org.assertj.core.api.Assertions.within;

/**
 * Pruebas de integración de {@link SolicitudJpaAdapter} y {@link EventoProcesadoRepository}
 * (F6): PostgreSQL 16 real con Testcontainers y las migraciones Flyway de {@code db/migration}
 * (V1 crea {@code solicitud} y {@code evento_procesado} con sus cinco CHECK; V2 crea el índice
 * único parcial {@code ux_solicitud_pendiente} y los dos índices de apoyo).
 *
 * <p>Sin transacción de prueba alrededor: cada llamada al repositorio se confirma o revierte
 * en su propia transacción, como en producción. La idempotencia sí necesita una transacción
 * explícita, que se abre con {@link TransactionTemplate}.</p>
 */
@DataJpaTest
@AutoConfigureTestDatabase(replace = AutoConfigureTestDatabase.Replace.NONE)
@Testcontainers
@Transactional(propagation = Propagation.NOT_SUPPORTED)
@Import(SolicitudJpaAdapter.class)
class SolicitudJpaAdapterIT {

    @Container
    static final PostgreSQLContainer<?> POSTGRES = new PostgreSQLContainer<>("postgres:16-alpine");

    private static final DocumentoCliente DOC = new DocumentoCliente("CLI0001");
    private static final DocumentoCliente OTRO_DOC = new DocumentoCliente("CLI0002");
    private static final CodigoProducto AHO = new CodigoProducto("AHO-01");
    private static final CodigoProducto CDT = new CodigoProducto("CDT-01");
    private static final ProductoConsultado INSTANTANEA = new ProductoConsultado(
            "AHO-01", "Cuenta de ahorros", "COP", new BigDecimal("50000.00"), new BigDecimal("4.25"), true);

    @DynamicPropertySource
    static void datasource(DynamicPropertyRegistry registro) {
        registro.add("spring.datasource.url", POSTGRES::getJdbcUrl);
        registro.add("spring.datasource.username", POSTGRES::getUsername);
        registro.add("spring.datasource.password", POSTGRES::getPassword);
    }

    @Autowired
    private SolicitudRepository repositorio;

    @Autowired
    private SolicitudJpaRepository jpa;

    @Autowired
    private EventoProcesadoRepository eventos;

    @Autowired
    private JdbcTemplate jdbc;

    @Autowired
    private PlatformTransactionManager transacciones;

    @BeforeEach
    void limpiar() {
        eventos.deleteAll();
        jpa.deleteAll();
    }

    // ---------------------------------------------------------------- datos de prueba

    private static Solicitud nueva(DocumentoCliente documento, CodigoProducto codigo, ProductoConsultado producto) {
        return Solicitud.crear(new CrearSolicitudCmd(documento.numero(), codigo.valor(),
                new BigDecimal("100000.00"), Moneda.COP), producto);
    }

    private static Solicitud conFecha(UUID id, DocumentoCliente documento, CodigoProducto codigo, Instant creadoEn) {
        return Solicitud.rehidratar(id, documento, codigo, new Monto(new BigDecimal("100000.00")), Moneda.COP,
                EstadoSolicitud.PENDIENTE, null, INSTANTANEA, creadoEn, creadoEn, 0L);
    }

    private int insertarCrudo(String estado, String motivo, String nombre, String monedaProducto, BigDecimal montoMin,
                              BigDecimal tasa, Boolean activo, String moneda) {
        return jdbc.update("insert into solicitud (id, documento, codigo_producto, monto_inicial, moneda, estado, "
                        + "motivo_rechazo, producto_nombre, producto_moneda, producto_monto_minimo, producto_tasa_anual, "
                        + "producto_activo, creado_en, actualizado_en, version) values (?, 'CLI9999', 'AHO-01', "
                        + "100000.00, ?, ?, ?, ?, ?, ?, ?, ?, now(), now(), 0)",
                UUID.randomUUID(), moneda, estado, motivo, nombre, monedaProducto, montoMin, tasa, activo);
    }

    private static List<UUID> ids(Page<Solicitud> pagina) {
        return pagina.map(Solicitud::id).getContent();
    }

    // ---------------------------------------------------------------- guardar y leer

    @Test
    @DisplayName("guardar deja la fila PENDIENTE con version 0 y buscarPorId devuelve la instantánea completa")
    void guardarYBuscarPorId() {
        Solicitud creada = repositorio.guardar(nueva(DOC, AHO, INSTANTANEA));

        assertThat(creada.id()).isNotNull();
        assertThat(creada.version()).isZero();
        assertThat(creada.estado()).isEqualTo(EstadoSolicitud.PENDIENTE);
        assertThat(creada.motivoRechazo()).isNull();

        Optional<Solicitud> leida = repositorio.buscarPorId(creada.id());
        assertThat(leida).isPresent();
        Solicitud s = leida.orElseThrow();
        assertThat(s.id()).isEqualTo(creada.id());
        assertThat(s.documentoCliente()).isEqualTo(DOC);
        assertThat(s.codigoProducto()).isEqualTo(AHO);
        assertThat(s.montoInicial().importe()).isEqualByComparingTo("100000.00");
        assertThat(s.moneda()).isEqualTo(Moneda.COP);
        assertThat(s.estado()).isEqualTo(EstadoSolicitud.PENDIENTE);
        assertThat(s.motivoRechazo()).isNull();
        assertThat(s.producto()).isNotNull();
        assertThat(s.producto().codigo()).isEqualTo("AHO-01");
        assertThat(s.producto().nombre()).isEqualTo("Cuenta de ahorros");
        assertThat(s.producto().moneda()).isEqualTo("COP");
        assertThat(s.producto().montoMinimo()).isEqualByComparingTo("50000.00");
        assertThat(s.producto().tasaAnual()).isEqualByComparingTo("4.25");
        assertThat(s.producto().activo()).isTrue();
        assertThat(s.creadoEn()).isCloseTo(creada.creadoEn(), within(1, ChronoUnit.MICROS));
        assertThat(s.actualizadoEn()).isCloseTo(creada.actualizadoEn(), within(1, ChronoUnit.MICROS));
        assertThat(s.version()).isZero();

        assertThat(repositorio.buscarPorId(UUID.randomUUID())).isEmpty();
        assertThat(jpa.count()).isEqualTo(1);
    }

    @Test
    @DisplayName("aprobar y guardar sube la version a 1 y persiste el estado APROBADA")
    void aprobarSubeLaVersion() {
        Solicitud creada = repositorio.guardar(nueva(DOC, AHO, INSTANTANEA));

        Solicitud copia = repositorio.buscarPorId(creada.id()).orElseThrow();
        copia.aprobar("asesor-01");
        Solicitud guardada = repositorio.guardar(copia);

        assertThat(guardada.estado()).isEqualTo(EstadoSolicitud.APROBADA);
        assertThat(guardada.version()).isEqualTo(1);
        assertThat(guardada.motivoRechazo()).isNull();

        Solicitud enBase = repositorio.buscarPorId(creada.id()).orElseThrow();
        assertThat(enBase.estado()).isEqualTo(EstadoSolicitud.APROBADA);
        assertThat(enBase.version()).isEqualTo(1);
        assertThat(enBase.producto()).isNotNull();
    }

    @Test
    @DisplayName("sin instantánea (PRODUCTO_NO_EXISTE) las cinco columnas producto_* quedan nulas y el viaje devuelve null")
    void instantaneaNulaSeGuardaYVuelveNull() {
        Solicitud rechazada = nueva(DOC, AHO, null);
        rechazada.rechazar(MotivoRechazo.PRODUCTO_NO_EXISTE);

        Solicitud guardada = repositorio.guardar(rechazada);
        assertThat(guardada.producto()).isNull();
        assertThat(guardada.estado()).isEqualTo(EstadoSolicitud.RECHAZADA);
        assertThat(guardada.motivoRechazo()).isEqualTo(MotivoRechazo.PRODUCTO_NO_EXISTE);

        Solicitud leida = repositorio.buscarPorId(guardada.id()).orElseThrow();
        assertThat(leida.producto()).isNull();
        assertThat(leida.estado()).isEqualTo(EstadoSolicitud.RECHAZADA);
        assertThat(leida.motivoRechazo()).isEqualTo(MotivoRechazo.PRODUCTO_NO_EXISTE);

        Map<String, Object> fila = jdbc.queryForMap("select producto_nombre, producto_moneda, producto_monto_minimo, "
                + "producto_tasa_anual, producto_activo from solicitud where id = ?", guardada.id());
        assertThat(fila.get("producto_nombre")).isNull();
        assertThat(fila.get("producto_moneda")).isNull();
        assertThat(fila.get("producto_monto_minimo")).isNull();
        assertThat(fila.get("producto_tasa_anual")).isNull();
        assertThat(fila.get("producto_activo")).isNull();
    }

    @Test
    @DisplayName("una RECHAZADA por reglas conserva la instantánea del producto que devolvió el catálogo")
    void rechazadaConMotivoDeReglasConservaLaInstantanea() {
        Solicitud rechazada = nueva(DOC, AHO, INSTANTANEA);
        rechazada.rechazar(MotivoRechazo.PRODUCTO_INACTIVO);

        Solicitud guardada = repositorio.guardar(rechazada);
        Solicitud leida = repositorio.buscarPorId(guardada.id()).orElseThrow();

        assertThat(leida.estado()).isEqualTo(EstadoSolicitud.RECHAZADA);
        assertThat(leida.motivoRechazo()).isEqualTo(MotivoRechazo.PRODUCTO_INACTIVO);
        assertThat(leida.producto()).isNotNull();
        assertThat(leida.producto().codigo()).isEqualTo("AHO-01");
        assertThat(leida.producto().nombre()).isEqualTo("Cuenta de ahorros");
        assertThat(leida.producto().moneda()).isEqualTo("COP");
        assertThat(leida.producto().montoMinimo()).isEqualByComparingTo("50000.00");
        assertThat(leida.producto().tasaAnual()).isEqualByComparingTo("4.25");
        assertThat(leida.producto().activo()).isTrue();
    }

    // ---------------------------------------------------------------- RN-05 e índice parcial

    @Test
    @DisplayName("dos PENDIENTE del mismo documento y código: la segunda lanza 409 SOLICITUD_PENDIENTE_DUPLICADA")
    void duplicadoPendienteLanza409() {
        repositorio.guardar(nueva(DOC, AHO, INSTANTANEA));

        assertThatThrownBy(() -> repositorio.guardar(nueva(DOC, AHO, INSTANTANEA)))
                .isInstanceOf(SolicitudPendienteDuplicadaException.class)
                .hasMessageContaining("pendiente")
                .satisfies(e -> {
                    SolicitudPendienteDuplicadaException ex = (SolicitudPendienteDuplicadaException) e;
                    assertThat(ex.codigo()).isEqualTo("SOLICITUD_PENDIENTE_DUPLICADA");
                    assertThat(ex.httpStatus()).isEqualTo(HttpStatus.CONFLICT);
                });

        assertThat(jpa.count()).isEqualTo(1);
        assertThat(repositorio.existePendiente(DOC, AHO)).isTrue();
    }

    @Test
    @DisplayName("el índice parcial solo mira las PENDIENTE: una APROBADA o una RECHAZADA conviven con una nueva PENDIENTE")
    void aprobadaYRechazadaConvivenConPendiente() {
        // APROBADA antigua del mismo documento y producto
        Solicitud primera = repositorio.guardar(nueva(DOC, AHO, INSTANTANEA));
        primera.aprobar("asesor-01");
        repositorio.guardar(primera);

        assertThat(repositorio.existePendiente(DOC, AHO)).isFalse();

        // una nueva PENDIENTE del mismo cliente y producto se admite
        Solicitud segunda = repositorio.guardar(nueva(DOC, AHO, INSTANTANEA));
        assertThat(segunda.estado()).isEqualTo(EstadoSolicitud.PENDIENTE);
        assertThat(repositorio.existePendiente(DOC, AHO)).isTrue();

        // mientras la segunda sigue PENDIENTE, otra más no
        assertThatThrownBy(() -> repositorio.guardar(nueva(DOC, AHO, INSTANTANEA)))
                .isInstanceOf(SolicitudPendienteDuplicadaException.class);

        // cerrada como RECHAZADA, vuelve a caber una PENDIENTE
        Solicitud copia = repositorio.buscarPorId(segunda.id()).orElseThrow();
        copia.rechazar(MotivoRechazo.MONTO_INSUFICIENTE);
        repositorio.guardar(copia);

        Solicitud tercera = repositorio.guardar(nueva(DOC, AHO, INSTANTANEA));
        assertThat(tercera.estado()).isEqualTo(EstadoSolicitud.PENDIENTE);
        assertThat(jpa.count()).isEqualTo(3);
    }

    @Test
    @DisplayName("existePendiente distingue documento, código y estado")
    void existePendienteDistingueDocumentoCodigoYEstado() {
        repositorio.guardar(nueva(DOC, AHO, INSTANTANEA));

        assertThat(repositorio.existePendiente(DOC, AHO)).isTrue();
        assertThat(repositorio.existePendiente(OTRO_DOC, AHO)).isFalse();
        assertThat(repositorio.existePendiente(DOC, CDT)).isFalse();
    }

    // ---------------------------------------------------------------- listado por cliente

    @Test
    @DisplayName("listarPorCliente devuelve las del documento ordenadas por creadoEn descendente y pagina")
    void listarPorClienteOrdenaYPagina() {
        Instant t0 = Instant.parse("2026-01-10T10:00:00Z");
        UUID antiguo = UUID.randomUUID();
        UUID medio = UUID.randomUUID();
        UUID nuevo = UUID.randomUUID();
        // tres PENDIENTE del mismo cliente con códigos distintos: RN-05 prohíbe repetir código
        repositorio.guardar(conFecha(antiguo, DOC, AHO, t0));
        repositorio.guardar(conFecha(medio, DOC, CDT, t0.plus(1, ChronoUnit.HOURS)));
        repositorio.guardar(conFecha(nuevo, DOC, new CodigoProducto("TCE-01"), t0.plus(2, ChronoUnit.HOURS)));
        repositorio.guardar(conFecha(UUID.randomUUID(), OTRO_DOC, AHO, t0.plus(3, ChronoUnit.HOURS)));

        Page<Solicitud> primera = repositorio.listarPorCliente(DOC, PageRequest.of(0, 2));
        assertThat(primera.getTotalElements()).isEqualTo(3);
        assertThat(primera.getTotalPages()).isEqualTo(2);
        assertThat(ids(primera)).containsExactly(nuevo, medio);

        Page<Solicitud> segunda = repositorio.listarPorCliente(DOC, PageRequest.of(1, 2));
        assertThat(ids(segunda)).containsExactly(antiguo);

        // un orden pedido por quien llama no pisa el de la consulta: manda creadoEn descendente
        Page<Solicitud> conSort = repositorio.listarPorCliente(DOC, PageRequest.of(0, 10, Sort.by("documento")));
        assertThat(ids(conSort)).containsExactly(nuevo, medio, antiguo);

        // el listado trae la instantánea y el estado de cada fila
        Solicitud primeraFila = primera.getContent().get(0);
        assertThat(primeraFila.producto()).isNotNull();
        assertThat(primeraFila.creadoEn()).isCloseTo(t0.plus(2, ChronoUnit.HOURS), within(1, ChronoUnit.MICROS));
        assertThat(primeraFila.estado()).isEqualTo(EstadoSolicitud.PENDIENTE);
    }

    // ---------------------------------------------------------------- UPDATE masivo del evento

    @Test
    @DisplayName("rechazarPendientes pasa a RECHAZADA solo las PENDIENTE del código, con motivo PRODUCTO_DESACTIVADO y version + 1")
    void rechazarPendientesSoloAfectaPendientesDelProductoYSubeVersion() {
        Solicitud pendienteUno = repositorio.guardar(nueva(DOC, AHO, INSTANTANEA));
        Solicitud pendienteDos = repositorio.guardar(nueva(OTRO_DOC, AHO, INSTANTANEA));

        Solicitud aprobada = repositorio.guardar(nueva(new DocumentoCliente("CLI0003"), AHO, INSTANTANEA));
        aprobada.aprobar("asesor-01");
        repositorio.guardar(aprobada);

        Solicitud rechazada = nueva(new DocumentoCliente("CLI0004"), AHO, INSTANTANEA);
        rechazada.rechazar(MotivoRechazo.MONEDA_NO_COINCIDE);
        repositorio.guardar(rechazada);

        Solicitud otroProducto = repositorio.guardar(nueva(DOC, CDT, INSTANTANEA));

        Instant antes = Instant.now();
        int afectadas = repositorio.rechazarPendientes("AHO-01");
        assertThat(afectadas).isEqualTo(2);

        for (Solicitud pendiente : List.of(pendienteUno, pendienteDos)) {
            Solicitud enBase = repositorio.buscarPorId(pendiente.id()).orElseThrow();
            assertThat(enBase.estado()).isEqualTo(EstadoSolicitud.RECHAZADA);
            assertThat(enBase.motivoRechazo()).isEqualTo(MotivoRechazo.PRODUCTO_DESACTIVADO);
            assertThat(enBase.version()).isEqualTo(1);
            assertThat(enBase.actualizadoEn()).isAfterOrEqualTo(antes.minus(1, ChronoUnit.MICROS));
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

        // otro producto sigue PENDIENTE
        assertThat(repositorio.buscarPorId(otroProducto.id()).orElseThrow().estado()).isEqualTo(EstadoSolicitud.PENDIENTE);

        // ya no quedan PENDIENTE de AHO-01 y repetir el UPDATE no afecta filas
        assertThat(repositorio.existePendiente(DOC, AHO)).isFalse();
        assertThat(repositorio.existePendiente(OTRO_DOC, AHO)).isFalse();
        assertThat(repositorio.rechazarPendientes("AHO-01")).isZero();
        assertThat(repositorio.rechazarPendientes("NO-EXISTE")).isZero();
    }

    @Test
    @DisplayName("un asesor con la version vieja no puede aprobar una solicitud que el evento ya rechazó")
    void asesorConVersionViejaChocaConElBloqueoOptimista() {
        Solicitud pendiente = repositorio.guardar(nueva(DOC, AHO, INSTANTANEA));
        Solicitud copiaDelAsesor = repositorio.buscarPorId(pendiente.id()).orElseThrow();
        assertThat(copiaDelAsesor.version()).isZero();

        assertThat(repositorio.rechazarPendientes("AHO-01")).isEqualTo(1);

        copiaDelAsesor.aprobar("asesor-01");
        assertThatThrownBy(() -> repositorio.guardar(copiaDelAsesor))
                .isInstanceOf(ObjectOptimisticLockingFailureException.class);

        Solicitud enBase = repositorio.buscarPorId(pendiente.id()).orElseThrow();
        assertThat(enBase.estado()).isEqualTo(EstadoSolicitud.RECHAZADA);
        assertThat(enBase.motivoRechazo()).isEqualTo(MotivoRechazo.PRODUCTO_DESACTIVADO);
        assertThat(enBase.version()).isEqualTo(1);
    }

    // ---------------------------------------------------------------- restricciones de la tabla

    @Test
    @DisplayName("ck_solicitud_motivo: RECHAZADA sin motivo y APROBADA con motivo se rechazan")
    void checkMotivo() {
        assertThatThrownBy(() -> insertarCrudo("RECHAZADA", null, null, null, null, null, null, "COP"))
                .isInstanceOf(DataIntegrityViolationException.class)
                .hasMessageContaining("ck_solicitud_motivo");

        assertThatThrownBy(() -> insertarCrudo("APROBADA", "MONEDA_NO_COINCIDE", "Cuenta", "COP",
                new BigDecimal("50000.00"), new BigDecimal("4.25"), true, "COP"))
                .isInstanceOf(DataIntegrityViolationException.class)
                .hasMessageContaining("ck_solicitud_motivo");
    }

    @Test
    @DisplayName("ck_solicitud_instantanea: la instantánea va completa o no va; ck_solicitud_sin_producto: sin instantánea solo con PRODUCTO_NO_EXISTE")
    void checkInstantaneaYSinProducto() {
        // instantánea a medias
        assertThatThrownBy(() -> insertarCrudo("PENDIENTE", null, "Cuenta", null, null, null, null, "COP"))
                .isInstanceOf(DataIntegrityViolationException.class)
                .hasMessageContaining("ck_solicitud_instantanea");

        // RECHAZADA por un motivo distinto de PRODUCTO_NO_EXISTE y sin instantánea
        assertThatThrownBy(() -> insertarCrudo("RECHAZADA", "PRODUCTO_INACTIVO", null, null, null, null, null, "COP"))
                .isInstanceOf(DataIntegrityViolationException.class)
                .hasMessageContaining("ck_solicitud_sin_producto");

        // PENDIENTE sin instantánea tampoco vale
        assertThatThrownBy(() -> insertarCrudo("PENDIENTE", null, null, null, null, null, null, "COP"))
                .isInstanceOf(DataIntegrityViolationException.class)
                .hasMessageContaining("ck_solicitud_sin_producto");

        // la única fila sin instantánea que la tabla admite es RECHAZADA con PRODUCTO_NO_EXISTE
        assertThat(insertarCrudo("RECHAZADA", "PRODUCTO_NO_EXISTE", null, null, null, null, null, "COP")).isEqualTo(1);

        // y la instantánea completa sin motivo sí vale
        assertThat(insertarCrudo("PENDIENTE", null, "Cuenta", "COP", new BigDecimal("50000.00"),
                new BigDecimal("4.25"), true, "COP")).isEqualTo(1);
    }

    @Test
    @DisplayName("ck_solicitud_estado y ck_solicitud_moneda rechazan valores fuera de dominio")
    void checkEstadoYMoneda() {
        assertThatThrownBy(() -> insertarCrudo("EN_TRAMITE", null, "Cuenta", "COP", new BigDecimal("50000.00"),
                new BigDecimal("4.25"), true, "COP"))
                .isInstanceOf(DataIntegrityViolationException.class)
                .hasMessageContaining("ck_solicitud_estado");

        assertThatThrownBy(() -> insertarCrudo("PENDIENTE", null, "Cuenta", "COP", new BigDecimal("50000.00"),
                new BigDecimal("4.25"), true, "EUR"))
                .isInstanceOf(DataIntegrityViolationException.class)
                .hasMessageContaining("ck_solicitud_moneda");
    }

    // ---------------------------------------------------------------- idempotencia del consumo

    @Test
    @DisplayName("insertarSiNoExiste deja una sola fila por evento: la segunda devuelve 0 y la transacción sigue viva para el UPDATE")
    void eventoProcesadoEsIdempotente() {
        Solicitud pendiente = repositorio.guardar(nueva(DOC, AHO, INSTANTANEA));

        UUID eventoId = UUID.randomUUID();
        UUID productoId = UUID.randomUUID();
        Instant ahora = Instant.now();
        int[] resultados = new int[2];

        TransactionTemplate tx = new TransactionTemplate(transacciones);
        tx.executeWithoutResult(estado -> {
            resultados[0] = eventos.insertarSiNoExiste(eventoId, productoId, ahora);
            resultados[1] = eventos.insertarSiNoExiste(eventoId, productoId, ahora);
            // el INSERT repetido no abortó la transacción: el UPDATE masivo corre en la misma
            repositorio.rechazarPendientes("AHO-01");
        });

        assertThat(resultados).containsExactly(1, 0);
        assertThat(eventos.count()).isEqualTo(1);

        EventoProcesado fila = eventos.findById(eventoId).orElseThrow();
        assertThat(fila.getProductoId()).isEqualTo(productoId);
        assertThat(fila.getProcesadoEn()).isCloseTo(ahora, within(1, ChronoUnit.MICROS));

        Solicitud enBase = repositorio.buscarPorId(pendiente.id()).orElseThrow();
        assertThat(enBase.estado()).isEqualTo(EstadoSolicitud.RECHAZADA);
        assertThat(enBase.motivoRechazo()).isEqualTo(MotivoRechazo.PRODUCTO_DESACTIVADO);
        assertThat(enBase.version()).isEqualTo(1);
    }

    /** Configuración mínima del slice JPA: no hay todavía clase @SpringBootApplication (llega en F8). */
    @SpringBootConfiguration
    @EnableAutoConfiguration
    @EntityScan(basePackageClasses = SolicitudEntity.class)
    @EnableJpaRepositories(basePackageClasses = SolicitudJpaRepository.class)
    static class ConfiguracionDePrueba {
    }
}
