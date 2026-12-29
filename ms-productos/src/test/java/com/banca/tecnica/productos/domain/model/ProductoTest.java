package com.banca.tecnica.productos.domain.model;

import com.banca.tecnica.productos.domain.exception.DatosInvalidosException;
import com.banca.tecnica.productos.domain.exception.ProductoInactivoException;
import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;
import org.springframework.http.HttpStatus;

import java.math.BigDecimal;
import java.time.Instant;

import static org.assertj.core.api.Assertions.assertThat;
import static org.assertj.core.api.Assertions.assertThatCode;
import static org.assertj.core.api.Assertions.assertThatThrownBy;

/**
 * Pruebas del agregado Producto (§12.1): JUnit 5 y AssertJ, sin levantar Spring.
 * Los nueve nombres son los publicados en la especificación.
 */
class ProductoTest {

    private static final String CODIGO = "AHO-01";
    private static final String NOMBRE = "Cuenta de ahorros digital";
    private static final String DESCRIPCION = "Cuenta sin cuota de manejo, apertura en línea.";
    private static final BigDecimal TASA = new BigDecimal("4.25");
    private static final BigDecimal MONTO = new BigDecimal("50000.00");

    private static RegistrarProductoCmd alta(String codigo, TipoProducto tipo, Moneda moneda, EstadoProducto estado) {
        return new RegistrarProductoCmd(codigo, NOMBRE, tipo, DESCRIPCION, TASA, MONTO, moneda, estado);
    }

    private static RegistrarProductoCmd altaActiva() {
        return alta(CODIGO, TipoProducto.CUENTA_AHORROS, Moneda.COP, EstadoProducto.ACTIVO);
    }

    private static ActualizarProductoCmd cambio(String nombre, Moneda moneda, long version) {
        return new ActualizarProductoCmd(nombre, DESCRIPCION, new BigDecimal("5.10"), new BigDecimal("100000.00"),
                moneda, version);
    }

    @Test
    @DisplayName("registrar con estado ACTIVO deja el producto activo, con id y con creadoEn igual a actualizadoEn")
    void registrarNaceActivoConFechas() {
        Producto producto = Producto.registrar(altaActiva());

        assertThat(producto.estaActivo()).isTrue();
        assertThat(producto.estado()).isEqualTo(EstadoProducto.ACTIVO);
        assertThat(producto.id()).isNotNull();
        assertThat(producto.creadoEn()).isNotNull();
        assertThat(producto.creadoEn()).isEqualTo(producto.actualizadoEn());
        assertThat(producto.version()).isZero();
        assertThat(producto.codigo()).isEqualTo(new CodigoProducto(CODIGO));
        assertThat(producto.tasaAnual().valor()).isEqualByComparingTo("4.25");
        assertThat(producto.montoMinimo().importe()).isEqualByComparingTo("50000.00");
    }

    @Test
    @DisplayName("PRD-01: el alta puede nacer INACTIVO")
    void registrarRespetaEstadoInactivo() {
        Producto producto = Producto.registrar(alta(CODIGO, TipoProducto.CDT, Moneda.COP, EstadoProducto.INACTIVO));

        assertThat(producto.estaActivo()).isFalse();
        assertThat(producto.estado()).isEqualTo(EstadoProducto.INACTIVO);
    }

    @Test
    @DisplayName("RN-02: la tasa debe estar entre 0 y 100; los extremos se aceptan")
    void tasaFueraDeRango() {
        assertThatThrownBy(() -> new TasaInteres(new BigDecimal("-0.01")))
                .isInstanceOf(DatosInvalidosException.class)
                .hasMessageContaining("entre 0 y 100");
        assertThatThrownBy(() -> new TasaInteres(new BigDecimal("100.01")))
                .isInstanceOf(DatosInvalidosException.class)
                .hasMessageContaining("entre 0 y 100");

        assertThat(new TasaInteres(new BigDecimal("0")).valor()).isEqualByComparingTo("0.00");
        assertThat(new TasaInteres(new BigDecimal("100")).valor()).isEqualByComparingTo("100.00");
        assertThat(new TasaInteres(new BigDecimal("4.256")).valor()).isEqualByComparingTo("4.26");
    }

    @Test
    @DisplayName("RN-02: el monto mínimo no puede ser negativo")
    void montoMinimoNegativo() {
        assertThatThrownBy(() -> new Monto(new BigDecimal("-0.01")))
                .isInstanceOf(DatosInvalidosException.class)
                .hasMessageContaining("negativo");

        Monto cero = new Monto(new BigDecimal("0"));
        assertThat(cero.importe()).isEqualByComparingTo("0.00");
        assertThat(new Monto(new BigDecimal("100.00")).esMayorQue(cero)).isTrue();
        assertThat(cero.esMayorQue(new Monto(new BigDecimal("100.00")))).isFalse();
        assertThat(new Monto(new BigDecimal("10.10")).sumar(new Monto(new BigDecimal("20.20"))).importe())
                .isEqualByComparingTo("30.30");
    }

    @Test
    @DisplayName("RN-03: un producto en USD solo puede ser cuenta de ahorros o CDT")
    void usdSoloAhorrosYCdt() {
        assertThatCode(() -> Producto.registrar(alta("AHO-USD", TipoProducto.CUENTA_AHORROS, Moneda.USD, EstadoProducto.ACTIVO)))
                .doesNotThrowAnyException();
        assertThatCode(() -> Producto.registrar(alta("CDT-USD", TipoProducto.CDT, Moneda.USD, EstadoProducto.ACTIVO)))
                .doesNotThrowAnyException();

        for (TipoProducto tipo : new TipoProducto[]{TipoProducto.CUENTA_CORRIENTE, TipoProducto.TARJETA_CREDITO,
                TipoProducto.CREDITO_CONSUMO}) {
            assertThatThrownBy(() -> Producto.registrar(alta("XXX-01", tipo, Moneda.USD, EstadoProducto.ACTIVO)))
                    .isInstanceOf(DatosInvalidosException.class)
                    .hasMessageContaining("USD");
        }
        // el mismo tipo en COP sí se admite
        assertThatCode(() -> Producto.registrar(alta("CTE-01", TipoProducto.CUENTA_CORRIENTE, Moneda.COP, EstadoProducto.ACTIVO)))
                .doesNotThrowAnyException();
    }

    @Test
    @DisplayName("RN-01: código vacío, de un carácter, con espacio o de 21 caracteres se rechaza")
    void codigoConFormatoInvalido() {
        for (String invalido : new String[]{"", "A", "AHO 01", "A".repeat(21), "aho-01"}) {
            assertThatThrownBy(() -> new CodigoProducto(invalido))
                    .isInstanceOf(DatosInvalidosException.class)
                    .hasMessageContaining("código");
        }
        assertThatCode(() -> new CodigoProducto("AHO-01")).doesNotThrowAnyException();
        assertThatCode(() -> new CodigoProducto("A".repeat(20))).doesNotThrowAnyException();
        assertThat(new CodigoProducto("AHO-01")).isEqualTo(new CodigoProducto("AHO-01"));
        assertThat(new CodigoProducto("AHO-01").hashCode()).isEqualTo(new CodigoProducto("AHO-01").hashCode());
    }

    @Test
    @DisplayName("RN-04: actualizar un producto inactivo lanza ProductoInactivoException (409)")
    void actualizarEnInactivo() {
        Producto producto = Producto.registrar(alta(CODIGO, TipoProducto.CDT, Moneda.COP, EstadoProducto.INACTIVO));

        assertThatThrownBy(() -> producto.actualizar(cambio("Otro nombre", Moneda.COP, 0L)))
                .isInstanceOf(ProductoInactivoException.class)
                .hasMessageContaining("inactivo")
                .satisfies(e -> {
                    ProductoInactivoException ex = (ProductoInactivoException) e;
                    assertThat(ex.codigo()).isEqualTo("PRODUCTO_INACTIVO");
                    assertThat(ex.httpStatus()).isEqualTo(HttpStatus.CONFLICT);
                });
        assertThat(producto.nombre()).isEqualTo(NOMBRE);
    }

    @Test
    @DisplayName("RN-01: actualizar no cambia el código ni el tipo ni el estado")
    void actualizarNoCambiaCodigo() {
        Producto producto = Producto.registrar(altaActiva());
        CodigoProducto antes = producto.codigo();
        Instant actualizadoAntes = producto.actualizadoEn();
        Instant creadoAntes = producto.creadoEn();

        producto.actualizar(cambio("Cuenta de ahorros digital plus", Moneda.COP, 0L));

        assertThat(producto.codigo()).isEqualTo(antes);
        assertThat(producto.tipo()).isEqualTo(TipoProducto.CUENTA_AHORROS);
        assertThat(producto.estado()).isEqualTo(EstadoProducto.ACTIVO);
        assertThat(producto.nombre()).isEqualTo("Cuenta de ahorros digital plus");
        assertThat(producto.tasaAnual().valor()).isEqualByComparingTo("5.10");
        assertThat(producto.montoMinimo().importe()).isEqualByComparingTo("100000.00");
        assertThat(producto.actualizadoEn()).isAfterOrEqualTo(actualizadoAntes);
        assertThat(producto.creadoEn()).isEqualTo(creadoAntes);
    }

    @Test
    @DisplayName("desactivar y reactivar: ACTIVO → INACTIVO → ACTIVO; desactivar un inactivo no cambia actualizadoEn")
    void desactivarYReactivar() {
        Producto producto = Producto.registrar(altaActiva());

        producto.desactivar();
        assertThat(producto.estaActivo()).isFalse();
        assertThat(producto.estado()).isEqualTo(EstadoProducto.INACTIVO);
        Instant trasDesactivar = producto.actualizadoEn();

        producto.desactivar();
        assertThat(producto.actualizadoEn()).isEqualTo(trasDesactivar);

        producto.reactivar();
        assertThat(producto.estaActivo()).isTrue();
        assertThat(producto.estado()).isEqualTo(EstadoProducto.ACTIVO);
        assertThat(producto.actualizadoEn()).isAfterOrEqualTo(trasDesactivar);

        // volver a reactivar un activo no cambia nada
        Instant trasReactivar = producto.actualizadoEn();
        producto.reactivar();
        assertThat(producto.actualizadoEn()).isEqualTo(trasReactivar);
    }
}
