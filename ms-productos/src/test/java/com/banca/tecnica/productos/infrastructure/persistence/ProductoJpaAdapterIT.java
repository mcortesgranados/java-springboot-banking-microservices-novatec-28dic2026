package com.banca.tecnica.productos.infrastructure.persistence;

import com.banca.tecnica.productos.domain.exception.CodigoDuplicadoException;
import com.banca.tecnica.productos.domain.model.ActualizarProductoCmd;
import com.banca.tecnica.productos.domain.model.CodigoProducto;
import com.banca.tecnica.productos.domain.model.EstadoProducto;
import com.banca.tecnica.productos.domain.model.FiltroProducto;
import com.banca.tecnica.productos.domain.model.Moneda;
import com.banca.tecnica.productos.domain.model.Producto;
import com.banca.tecnica.productos.domain.model.RegistrarProductoCmd;
import com.banca.tecnica.productos.domain.model.TipoProducto;
import com.banca.tecnica.productos.domain.port.out.ProductoRepository;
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
import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.http.HttpStatus;
import org.springframework.orm.ObjectOptimisticLockingFailureException;
import org.springframework.test.context.DynamicPropertyRegistry;
import org.springframework.test.context.DynamicPropertySource;
import org.springframework.transaction.annotation.Propagation;
import org.springframework.transaction.annotation.Transactional;
import org.testcontainers.containers.PostgreSQLContainer;
import org.testcontainers.junit.jupiter.Container;
import org.testcontainers.junit.jupiter.Testcontainers;

import java.math.BigDecimal;
import java.time.Instant;
import java.time.temporal.ChronoUnit;
import java.util.List;
import java.util.Optional;
import java.util.UUID;

import static org.assertj.core.api.Assertions.assertThat;
import static org.assertj.core.api.Assertions.assertThatThrownBy;
import static org.assertj.core.api.Assertions.within;

/**
 * Pruebas de integración de {@link ProductoJpaAdapter} (F2-T5): PostgreSQL 16 real con
 * Testcontainers y las migraciones Flyway de {@code db/migration} (V1 crea la tabla con
 * sus CHECK y {@code uq_producto_codigo}). Sin transacción de prueba alrededor: cada
 * llamada al repositorio se confirma o revierte en su propia transacción, como en producción.
 */
@DataJpaTest
@AutoConfigureTestDatabase(replace = AutoConfigureTestDatabase.Replace.NONE)
@Testcontainers
@Transactional(propagation = Propagation.NOT_SUPPORTED)
@Import(ProductoJpaAdapter.class)
class ProductoJpaAdapterIT {

    @Container
    static final PostgreSQLContainer<?> POSTGRES = new PostgreSQLContainer<>("postgres:16-alpine");

    @DynamicPropertySource
    static void datasource(DynamicPropertyRegistry registro) {
        registro.add("spring.datasource.url", POSTGRES::getJdbcUrl);
        registro.add("spring.datasource.username", POSTGRES::getUsername);
        registro.add("spring.datasource.password", POSTGRES::getPassword);
    }

    @Autowired
    private ProductoRepository repositorio;

    @Autowired
    private ProductoJpaRepository jpa;

    @Autowired
    private JdbcTemplate jdbc;

    @BeforeEach
    void limpiar() {
        jpa.deleteAll();
    }

    // ---------------------------------------------------------------- datos de prueba

    private static Producto producto(String codigo, TipoProducto tipo, Moneda moneda, EstadoProducto estado,
                                     String tasa, String monto) {
        return Producto.registrar(new RegistrarProductoCmd(codigo, "Producto " + codigo, tipo,
                "Descripción de " + codigo, new BigDecimal(tasa), new BigDecimal(monto), moneda, estado));
    }

    private static ActualizarProductoCmd cambio(String nombre, String tasa, String monto, Moneda moneda, long version) {
        return new ActualizarProductoCmd(nombre, "Descripción actualizada", new BigDecimal(tasa), new BigDecimal(monto),
                moneda, version);
    }

    private static List<String> codigos(Page<Producto> pagina) {
        return pagina.map(p -> p.codigo().valor()).getContent();
    }

    /**
     * Inserta una fila saltándose el dominio para probar los CHECK de la tabla (F13-T2): el
     * agregado no deja construir values inválidos, así que la única forma de ver la restricción
     * de la base es el INSERT crudo.
     */
    private int insertarCrudo(String codigo, String tipo, String moneda, String estado, String tasa, String monto) {
        return jdbc.update("insert into producto (id, codigo, nombre, tipo, descripcion, tasa_anual, monto_minimo, "
                        + "moneda, estado, creado_en, actualizado_en, version) "
                        + "values (?, ?, 'Producto crudo', ?, 'Fila insertada sin pasar por el dominio', ?, ?, ?, ?, now(), now(), 0)",
                UUID.randomUUID(), codigo, tipo, new BigDecimal(tasa), new BigDecimal(monto), moneda, estado);
    }

    // ---------------------------------------------------------------- casos

    @Test
    @DisplayName("guardar deja la fila con id, version 0 y fechas, y buscar la devuelve por código")
    void guardarYBuscarPorCodigo() {
        Producto creado = repositorio.guardar(producto("AHO-01", TipoProducto.CUENTA_AHORROS, Moneda.COP,
                EstadoProducto.ACTIVO, "4.25", "50000.00"));

        assertThat(creado.id()).isNotNull();
        assertThat(creado.version()).isZero();
        assertThat(creado.estaActivo()).isTrue();

        Optional<Producto> leido = repositorio.buscar("AHO-01");
        assertThat(leido).isPresent();
        Producto p = leido.orElseThrow();
        assertThat(p.id()).isEqualTo(creado.id());
        assertThat(p.codigo().valor()).isEqualTo("AHO-01");
        assertThat(p.nombre()).isEqualTo("Producto AHO-01");
        assertThat(p.tipo()).isEqualTo(TipoProducto.CUENTA_AHORROS);
        assertThat(p.descripcion()).isEqualTo("Descripción de AHO-01");
        assertThat(p.tasaAnual().valor()).isEqualByComparingTo("4.25");
        assertThat(p.montoMinimo().importe()).isEqualByComparingTo("50000.00");
        assertThat(p.moneda()).isEqualTo(Moneda.COP);
        assertThat(p.estado()).isEqualTo(EstadoProducto.ACTIVO);
        assertThat(p.creadoEn()).isCloseTo(creado.creadoEn(), within(1, ChronoUnit.MICROS));
        assertThat(p.actualizadoEn()).isCloseTo(creado.actualizadoEn(), within(1, ChronoUnit.MICROS));
        assertThat(p.version()).isZero();

        assertThat(repositorio.buscar("NO-EXISTE")).isEmpty();
        assertThat(repositorio.existePorCodigo(new CodigoProducto("AHO-01"))).isTrue();
        assertThat(repositorio.existePorCodigo(new CodigoProducto("OTRO-01"))).isFalse();
        assertThat(jpa.count()).isEqualTo(1);
    }

    @Test
    @DisplayName("un código repetido lanza CodigoDuplicadoException (409 CODIGO_DUPLICADO) y no un 500")
    void codigoDuplicadoLanza409() {
        repositorio.guardar(producto("CDT-01", TipoProducto.CDT, Moneda.COP, EstadoProducto.ACTIVO, "6.50", "1000000.00"));
        Producto otro = producto("CDT-01", TipoProducto.CDT, Moneda.COP, EstadoProducto.ACTIVO, "7.00", "2000000.00");

        assertThatThrownBy(() -> repositorio.guardar(otro))
                .isInstanceOf(CodigoDuplicadoException.class)
                .hasMessageContaining("CDT-01")
                .satisfies(e -> {
                    CodigoDuplicadoException ex = (CodigoDuplicadoException) e;
                    assertThat(ex.codigo()).isEqualTo("CODIGO_DUPLICADO");
                    assertThat(ex.httpStatus()).isEqualTo(HttpStatus.CONFLICT);
                });

        assertThat(jpa.count()).isEqualTo(1);
        assertThat(repositorio.buscar("CDT-01").orElseThrow().tasaAnual().valor()).isEqualByComparingTo("6.50");
    }

    @Test
    @DisplayName("dos actualizaciones con la misma version: la segunda choca con el bloqueo optimista")
    void dosActualizacionesConLaMismaVersion() {
        repositorio.guardar(producto("AHO-02", TipoProducto.CUENTA_AHORROS, Moneda.COP, EstadoProducto.ACTIVO,
                "3.00", "10000.00"));

        Producto copiaA = repositorio.buscar("AHO-02").orElseThrow();
        Producto copiaB = repositorio.buscar("AHO-02").orElseThrow();
        assertThat(copiaA.version()).isZero();
        assertThat(copiaB.version()).isZero();

        copiaA.actualizar(cambio("Cuenta plus", "4.10", "20000.00", Moneda.COP, 0L));
        Producto guardadaA = repositorio.guardar(copiaA);
        assertThat(guardadaA.version()).isEqualTo(1);
        assertThat(guardadaA.nombre()).isEqualTo("Cuenta plus");

        copiaB.actualizar(cambio("Cuenta vieja", "9.99", "99000.00", Moneda.COP, 0L));
        assertThatThrownBy(() -> repositorio.guardar(copiaB))
                .isInstanceOf(ObjectOptimisticLockingFailureException.class);

        Producto enBase = repositorio.buscar("AHO-02").orElseThrow();
        assertThat(enBase.nombre()).isEqualTo("Cuenta plus");
        assertThat(enBase.version()).isEqualTo(1);
        assertThat(enBase.tasaAnual().valor()).isEqualByComparingTo("4.10");
        assertThat(enBase.actualizadoEn()).isAfterOrEqualTo(enBase.creadoEn());
    }

    @Test
    @DisplayName("los filtros por tipo, estado y rango de tasa se combinan, paginan y ordenan por código")
    void filtrosYPaginacion() {
        repositorio.guardar(producto("AHO-01", TipoProducto.CUENTA_AHORROS, Moneda.COP, EstadoProducto.ACTIVO, "4.25", "50000.00"));
        repositorio.guardar(producto("CDT-01", TipoProducto.CDT, Moneda.COP, EstadoProducto.ACTIVO, "6.50", "1000000.00"));
        repositorio.guardar(producto("CDT-02", TipoProducto.CDT, Moneda.USD, EstadoProducto.INACTIVO, "7.00", "2000.00"));
        repositorio.guardar(producto("CTE-01", TipoProducto.CUENTA_CORRIENTE, Moneda.COP, EstadoProducto.INACTIVO, "0.50", "0.00"));
        repositorio.guardar(producto("TDC-01", TipoProducto.TARJETA_CREDITO, Moneda.COP, EstadoProducto.ACTIVO, "24.90", "0.00"));

        // sin filtro: los cinco, ordenados por codigo ascendente
        Page<Producto> todos = repositorio.listar(FiltroProducto.vacio(), PageRequest.of(0, 10));
        assertThat(todos.getTotalElements()).isEqualTo(5);
        assertThat(codigos(todos)).containsExactly("AHO-01", "CDT-01", "CDT-02", "CTE-01", "TDC-01");

        // por tipo
        assertThat(codigos(repositorio.listar(new FiltroProducto(TipoProducto.CDT, null, null, null), PageRequest.of(0, 10))))
                .containsExactly("CDT-01", "CDT-02");

        // por estado
        assertThat(codigos(repositorio.listar(new FiltroProducto(null, EstadoProducto.INACTIVO, null, null), PageRequest.of(0, 10))))
                .containsExactly("CDT-02", "CTE-01");

        // por rango de tasa: [4.00, 7.00] incluye 4.25, 6.50 y 7.00
        Page<Producto> rango = repositorio.listar(new FiltroProducto(null, null, new BigDecimal("4.00"), new BigDecimal("7.00")),
                PageRequest.of(0, 10));
        assertThat(codigos(rango)).containsExactly("AHO-01", "CDT-01", "CDT-02");

        // solo tasaMin
        assertThat(repositorio.listar(new FiltroProducto(null, null, new BigDecimal("4.00"), null), PageRequest.of(0, 10))
                .getTotalElements()).isEqualTo(4);

        // tipo + estado
        assertThat(codigos(repositorio.listar(new FiltroProducto(TipoProducto.CDT, EstadoProducto.ACTIVO, null, null),
                PageRequest.of(0, 10)))).containsExactly("CDT-01");

        // combinación sin resultados
        assertThat(repositorio.listar(new FiltroProducto(TipoProducto.CDT, EstadoProducto.ACTIVO, new BigDecimal("10.00"), null),
                PageRequest.of(0, 10))).isEmpty();

        // paginación: tamaño 2 sobre los cinco
        Page<Producto> primera = repositorio.listar(FiltroProducto.vacio(), PageRequest.of(0, 2));
        assertThat(primera.getTotalElements()).isEqualTo(5);
        assertThat(primera.getTotalPages()).isEqualTo(3);
        assertThat(codigos(primera)).containsExactly("AHO-01", "CDT-01");
        assertThat(codigos(repositorio.listar(FiltroProducto.vacio(), PageRequest.of(2, 2)))).containsExactly("TDC-01");

        // si quien llama trae su propio orden, se respeta
        assertThat(codigos(repositorio.listar(FiltroProducto.vacio(), PageRequest.of(0, 10, Sort.by("codigo").descending()))))
                .startsWith("TDC-01").endsWith("AHO-01");

        // buscar un código inexistente no rompe
        assertThat(repositorio.buscar("ZZZ-99")).isEmpty();
    }

    // ---------------------------------------------------------------- restricciones de la tabla (F13-T2)

    @Test
    @DisplayName("ck_producto_tasa: una tasa fuera de [0, 100] se rechaza en la base y los extremos se admiten")
    void checkTasa() {
        assertThatThrownBy(() -> insertarCrudo("CHK-01", "CDT", "COP", "ACTIVO", "100.01", "1000.00"))
                .isInstanceOf(DataIntegrityViolationException.class)
                .hasMessageContaining("ck_producto_tasa");
        assertThatThrownBy(() -> insertarCrudo("CHK-02", "CDT", "COP", "ACTIVO", "-0.01", "1000.00"))
                .isInstanceOf(DataIntegrityViolationException.class)
                .hasMessageContaining("ck_producto_tasa");

        assertThat(insertarCrudo("CHK-03", "CDT", "COP", "ACTIVO", "0.00", "1000.00")).isEqualTo(1);
        assertThat(insertarCrudo("CHK-04", "CDT", "COP", "ACTIVO", "100.00", "1000.00")).isEqualTo(1);
        assertThat(jpa.count()).isEqualTo(2);
    }

    @Test
    @DisplayName("ck_producto_monto: un monto mínimo negativo se rechaza en la base y cero se admite")
    void checkMonto() {
        assertThatThrownBy(() -> insertarCrudo("CHK-11", "CDT", "COP", "ACTIVO", "5.00", "-0.01"))
                .isInstanceOf(DataIntegrityViolationException.class)
                .hasMessageContaining("ck_producto_monto");

        assertThat(insertarCrudo("CHK-12", "CDT", "COP", "ACTIVO", "5.00", "0.00")).isEqualTo(1);
        assertThat(jpa.count()).isEqualTo(1);
    }

    @Test
    @DisplayName("ck_producto_usd: en USD solo se admiten CUENTA_AHORROS y CDT; en COP cabe cualquier tipo")
    void checkMonedaUsd() {
        assertThatThrownBy(() -> insertarCrudo("CHK-21", "TARJETA_CREDITO", "USD", "ACTIVO", "24.90", "0.00"))
                .isInstanceOf(DataIntegrityViolationException.class)
                .hasMessageContaining("ck_producto_usd");
        assertThatThrownBy(() -> insertarCrudo("CHK-22", "CUENTA_CORRIENTE", "USD", "ACTIVO", "1.00", "0.00"))
                .isInstanceOf(DataIntegrityViolationException.class)
                .hasMessageContaining("ck_producto_usd");
        assertThatThrownBy(() -> insertarCrudo("CHK-23", "CREDITO_CONSUMO", "USD", "ACTIVO", "15.00", "0.00"))
                .isInstanceOf(DataIntegrityViolationException.class)
                .hasMessageContaining("ck_producto_usd");

        assertThat(insertarCrudo("CHK-24", "CUENTA_AHORROS", "USD", "ACTIVO", "0.50", "100.00")).isEqualTo(1);
        assertThat(insertarCrudo("CHK-25", "CDT", "USD", "ACTIVO", "7.00", "2000.00")).isEqualTo(1);
        assertThat(insertarCrudo("CHK-26", "TARJETA_CREDITO", "COP", "ACTIVO", "24.90", "0.00")).isEqualTo(1);
        assertThat(jpa.count()).isEqualTo(3);
    }

    @Test
    @DisplayName("ck_producto_tipo, ck_producto_moneda y ck_producto_estado rechazan valores fuera de dominio")
    void checkTipoMonedaYEstado() {
        assertThatThrownBy(() -> insertarCrudo("CHK-31", "INVERSION", "COP", "ACTIVO", "5.00", "1000.00"))
                .isInstanceOf(DataIntegrityViolationException.class)
                .hasMessageContaining("ck_producto_tipo");
        assertThatThrownBy(() -> insertarCrudo("CHK-32", "CDT", "EUR", "ACTIVO", "5.00", "1000.00"))
                .isInstanceOf(DataIntegrityViolationException.class)
                .hasMessageContaining("ck_producto_moneda");
        assertThatThrownBy(() -> insertarCrudo("CHK-33", "CDT", "COP", "SUSPENDIDO", "5.00", "1000.00"))
                .isInstanceOf(DataIntegrityViolationException.class)
                .hasMessageContaining("ck_producto_estado");

        assertThat(jpa.count()).isZero();
    }

    /** Configuración mínima del slice JPA: no hay todavía clase @SpringBootApplication (llega en F3). */
    @SpringBootConfiguration
    @EnableAutoConfiguration
    @EntityScan(basePackageClasses = ProductoEntity.class)
    @EnableJpaRepositories(basePackageClasses = ProductoJpaRepository.class)
    static class ConfiguracionDePrueba {
    }
}
