package com.banca.tecnica.solicitudes.domain.model;

/**
 * Motivo por el que una solicitud nace (o queda) RECHAZADA. Los cuatro primeros los decide
 * {@link ValidadorSolicitud} en su orden estable; PRODUCTO_DESACTIVADO solo llega por el
 * evento {@code ProductoDesactivado} (COM-02, UC-11).
 */
public enum MotivoRechazo {
    PRODUCTO_NO_EXISTE,
    PRODUCTO_INACTIVO,
    MONEDA_NO_COINCIDE,
    MONTO_INSUFICIENTE,
    PRODUCTO_DESACTIVADO
}
