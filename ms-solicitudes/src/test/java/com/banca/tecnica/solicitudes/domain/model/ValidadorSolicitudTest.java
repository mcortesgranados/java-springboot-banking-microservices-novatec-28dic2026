package com.banca.tecnica.solicitudes.domain.model;

import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;

import java.math.BigDecimal;

import static org.assertj.core.api.Assertions.assertThat;

/**
 * Pruebas del validador de solicitudes (§12.2): JUnit 5 y AssertJ, sin levantar Spring.
 * Los dos nombres son los publicados en la especificación.
 */
class ValidadorSolicitudTest {

    private final ValidadorSolicitud validador = new ValidadorSolicitud();

    private static ProductoConsultado producto(boolean activo, String moneda, String montoMinimo) {
        return new ProductoConsultado("AHO-01", "Cuenta de ahorros digital", moneda, new BigDecimal(montoMinimo),
                new BigDecimal("4.25"), activo);
    }

    @Test
    @DisplayName("ordenDeMotivos: producto nulo gana a todo; inactivo gana a moneda; moneda gana a monto; vacío si todo cumple")
    void ordenDeMotivos() {
        Monto insuficiente = new Monto(new BigDecimal("10000.00"));
        ProductoConsultado activoEnCop = producto(true, "COP", "50000.00");
        ProductoConsultado inactivoEnCop = producto(false, "COP", "50000.00");

        assertThat(validador.validar(null, insuficiente, Moneda.USD)).contains(MotivoRechazo.PRODUCTO_NO_EXISTE);
        assertThat(validador.validar(inactivoEnCop, insuficiente, Moneda.USD)).contains(MotivoRechazo.PRODUCTO_INACTIVO);
        assertThat(validador.validar(activoEnCop, insuficiente, Moneda.USD)).contains(MotivoRechazo.MONEDA_NO_COINCIDE);
        assertThat(validador.validar(activoEnCop, insuficiente, Moneda.COP)).contains(MotivoRechazo.MONTO_INSUFICIENTE);
        assertThat(validador.validar(activoEnCop, new Monto(new BigDecimal("50000.00")), Moneda.COP)).isEmpty();
    }

    @Test
    @DisplayName("montoExactoAlMinimo: un importe igual al mínimo cubre; un céntimo menos no")
    void montoExactoAlMinimo() {
        ProductoConsultado producto = producto(true, "USD", "1000.00");

        assertThat(validador.validar(producto, new Monto(new BigDecimal("1000.00")), Moneda.USD)).isEmpty();
        assertThat(validador.validar(producto, new Monto(new BigDecimal("1000.01")), Moneda.USD)).isEmpty();
        assertThat(validador.validar(producto, new Monto(new BigDecimal("999.99")), Moneda.USD))
                .contains(MotivoRechazo.MONTO_INSUFICIENTE);
    }
}
