package com.banca.tecnica.solicitudes.domain.model;

import com.banca.tecnica.solicitudes.domain.exception.DatosInvalidosException;
import com.banca.tecnica.solicitudes.domain.exception.SolicitudNoPendienteException;
import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;
import org.springframework.http.HttpStatus;

import java.math.BigDecimal;

import static org.assertj.core.api.Assertions.assertThat;
import static org.assertj.core.api.Assertions.assertThatThrownBy;

/**
 * Pruebas del agregado Solicitud (§12.2): JUnit 5 y AssertJ, sin levantar Spring.
 * Los cinco nombres son los publicados en la especificación.
 */
class SolicitudTest {

    private static final String DOCUMENTO = "1020304050";
    private static final ProductoConsultado PRODUCTO = new ProductoConsultado("AHO-01", "Cuenta de ahorros digital",
            "COP", new BigDecimal("50000.00"), new BigDecimal("4.25"), true);

    private static CrearSolicitudCmd pedido(String documento) {
        return new CrearSolicitudCmd(documento, "AHO-01", new BigDecimal("100000.00"), Moneda.COP);
    }

    private static Solicitud nueva() {
        return Solicitud.crear(pedido(DOCUMENTO), PRODUCTO);
    }

    @Test
    @DisplayName("crear deja la solicitud PENDIENTE, sin motivo, con instantánea, id y version 0")
    void crearPendiente() {
        Solicitud solicitud = nueva();

        assertThat(solicitud.estado()).isEqualTo(EstadoSolicitud.PENDIENTE);
        assertThat(solicitud.estaPendiente()).isTrue();
        assertThat(solicitud.estado().esFinal()).isFalse();
        assertThat(solicitud.motivoRechazo()).isNull();
        assertThat(solicitud.producto()).isEqualTo(PRODUCTO);
        assertThat(solicitud.id()).isNotNull();
        assertThat(solicitud.version()).isZero();
        assertThat(solicitud.creadoEn()).isNotNull();
        assertThat(solicitud.creadoEn()).isEqualTo(solicitud.actualizadoEn());
        assertThat(solicitud.documentoCliente()).isEqualTo(new DocumentoCliente(DOCUMENTO));
        assertThat(solicitud.codigoProducto()).isEqualTo(new CodigoProducto("AHO-01"));
        assertThat(solicitud.montoInicial().importe()).isEqualByComparingTo("100000.00");
        assertThat(solicitud.moneda()).isEqualTo(Moneda.COP);
        assertThat(solicitud.esDelProducto(new CodigoProducto("AHO-01"))).isTrue();
        assertThat(solicitud.esDelProducto(new CodigoProducto("CDT-01"))).isFalse();

        Solicitud sinProducto = Solicitud.crear(pedido(DOCUMENTO), null);
        assertThat(sinProducto.estaPendiente()).isTrue();
        assertThat(sinProducto.producto()).isNull();
    }

    @Test
    @DisplayName("rechazar deja la solicitud RECHAZADA con su motivo y esFinal() en true")
    void rechazarYMotivo() {
        Solicitud solicitud = nueva();

        solicitud.rechazar(MotivoRechazo.PRODUCTO_INACTIVO);

        assertThat(solicitud.estado()).isEqualTo(EstadoSolicitud.RECHAZADA);
        assertThat(solicitud.estaPendiente()).isFalse();
        assertThat(solicitud.estado().esFinal()).isTrue();
        assertThat(solicitud.motivoRechazo()).isEqualTo(MotivoRechazo.PRODUCTO_INACTIVO);
        assertThat(solicitud.actualizadoEn()).isAfterOrEqualTo(solicitud.creadoEn());

        Solicitud sinMotivo = nueva();
        assertThatThrownBy(() -> sinMotivo.rechazar(null))
                .isInstanceOf(DatosInvalidosException.class)
                .hasMessageContaining("motivo de rechazo");
        assertThat(sinMotivo.estaPendiente()).isTrue();
    }

    @Test
    @DisplayName("aprobar o rechazar sobre una solicitud cerrada lanza SolicitudNoPendienteException (409)")
    void aprobarCerrada() {
        Solicitud aprobada = nueva();
        aprobada.aprobar("asesor-01");
        assertThat(aprobada.estado()).isEqualTo(EstadoSolicitud.APROBADA);
        assertThat(aprobada.motivoRechazo()).isNull();

        assertThatThrownBy(() -> aprobada.aprobar("asesor-02"))
                .isInstanceOf(SolicitudNoPendienteException.class)
                .hasMessageContaining("pendiente")
                .satisfies(e -> assertThat(((SolicitudNoPendienteException) e).httpStatus())
                        .isEqualTo(HttpStatus.CONFLICT));
        assertThatThrownBy(() -> aprobada.rechazar(MotivoRechazo.PRODUCTO_DESACTIVADO))
                .isInstanceOf(SolicitudNoPendienteException.class);
        assertThat(aprobada.estado()).isEqualTo(EstadoSolicitud.APROBADA);

        Solicitud rechazada = nueva();
        rechazada.rechazar(MotivoRechazo.MONTO_INSUFICIENTE);
        assertThatThrownBy(() -> rechazada.aprobar("asesor-01"))
                .isInstanceOf(SolicitudNoPendienteException.class);
        assertThatThrownBy(() -> rechazada.rechazar(MotivoRechazo.PRODUCTO_NO_EXISTE))
                .isInstanceOf(SolicitudNoPendienteException.class);
        assertThat(rechazada.estado()).isEqualTo(EstadoSolicitud.RECHAZADA);
        assertThat(rechazada.motivoRechazo()).isEqualTo(MotivoRechazo.MONTO_INSUFICIENTE);
    }

    @Test
    @DisplayName("documentoInvalido: vacío o de 5 caracteres es 400 DATOS_INVALIDOS; el documento no se normaliza")
    void documentoInvalido() {
        assertThatThrownBy(() -> Solicitud.crear(pedido(""), PRODUCTO))
                .isInstanceOf(DatosInvalidosException.class)
                .hasMessageContaining("documento del cliente");
        assertThatThrownBy(() -> Solicitud.crear(pedido("12345"), PRODUCTO))
                .isInstanceOf(DatosInvalidosException.class)
                .satisfies(e -> assertThat(((DatosInvalidosException) e).codigo()).isEqualTo("DATOS_INVALIDOS"));
        assertThatThrownBy(() -> Solicitud.crear(pedido(null), PRODUCTO))
                .isInstanceOf(DatosInvalidosException.class);
        assertThatThrownBy(() -> Solicitud.crear(pedido("102030405012345678901"), PRODUCTO))
                .isInstanceOf(DatosInvalidosException.class);
        assertThatThrownBy(() -> Solicitud.crear(pedido("1020-3040"), PRODUCTO))
                .isInstanceOf(DatosInvalidosException.class);

        assertThat(new DocumentoCliente("abc123").numero()).isEqualTo("abc123");
        assertThat(new DocumentoCliente("1020304050").numero()).isEqualTo("1020304050");
    }

    @Test
    @DisplayName("actualizarInstantanea reemplaza la instantánea y admite null")
    void actualizarInstantanea() {
        Solicitud solicitud = nueva();
        ProductoConsultado actualizado = new ProductoConsultado("AHO-01", "Cuenta de ahorros digital", "COP",
                new BigDecimal("80000.00"), new BigDecimal("5.10"), false);

        solicitud.actualizarInstantanea(actualizado);
        assertThat(solicitud.producto()).isEqualTo(actualizado);
        assertThat(solicitud.producto().activo()).isFalse();
        assertThat(solicitud.producto().montoMinimo()).isEqualByComparingTo("80000.00");
        assertThat(solicitud.estaPendiente()).isTrue();

        solicitud.actualizarInstantanea(null);
        assertThat(solicitud.producto()).isNull();
    }
}
