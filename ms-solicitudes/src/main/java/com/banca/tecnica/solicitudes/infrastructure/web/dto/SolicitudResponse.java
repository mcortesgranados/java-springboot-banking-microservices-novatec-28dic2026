package com.banca.tecnica.solicitudes.infrastructure.web.dto;

import com.banca.tecnica.solicitudes.domain.model.EstadoSolicitud;
import com.banca.tecnica.solicitudes.domain.model.Moneda;
import com.banca.tecnica.solicitudes.domain.model.MotivoRechazo;
import com.banca.tecnica.solicitudes.domain.model.ProductoConsultado;
import com.banca.tecnica.solicitudes.domain.model.Solicitud;

import java.math.BigDecimal;
import java.time.Instant;
import java.util.UUID;

/**
 * Respuesta de las cuatro rutas de solicitudes (§5.6 a §5.9): el estado y el motivo tal como
 * quedaron guardados y la instantánea del producto, que es {@code null} cuando el motivo es
 * {@code PRODUCTO_NO_EXISTE}. No expone {@code version}: no forma parte del contrato.
 */
public record SolicitudResponse(
        UUID id,
        String documento,
        String codigoProducto,
        BigDecimal montoInicial,
        Moneda moneda,
        EstadoSolicitud estado,
        MotivoRechazo motivoRechazo,
        Producto producto,
        Instant creadoEn,
        Instant actualizadoEn) {

    /** Instantánea del producto tal como se publicó en §5.6: los seis campos de la copia. */
    public record Producto(String codigo, String nombre, String moneda, BigDecimal montoMinimo,
                           BigDecimal tasaAnual, boolean activo) {
    }

    public static SolicitudResponse desde(Solicitud solicitud) {
        ProductoConsultado instantanea = solicitud.producto();
        return new SolicitudResponse(
                solicitud.id(),
                solicitud.documentoCliente().numero(),
                solicitud.codigoProducto().valor(),
                solicitud.montoInicial().importe(),
                solicitud.moneda(),
                solicitud.estado(),
                solicitud.motivoRechazo(),
                instantanea == null ? null : new Producto(
                        instantanea.codigo(),
                        instantanea.nombre(),
                        instantanea.moneda(),
                        instantanea.montoMinimo(),
                        instantanea.tasaAnual(),
                        instantanea.activo()),
                solicitud.creadoEn(),
                solicitud.actualizadoEn());
    }
}
