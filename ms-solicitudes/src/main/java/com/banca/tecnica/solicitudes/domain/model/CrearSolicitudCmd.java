package com.banca.tecnica.solicitudes.domain.model;

import java.math.BigDecimal;

/**
 * Datos de entrada del alta de una solicitud (§4.2, decisión de nombre). Llegan tal cual
 * del contrato {@code SolicitudRequest}; los objetos de valor los construye
 * {@link Solicitud#crear(CrearSolicitudCmd, ProductoConsultado)} y los rechaza con 400.
 */
public record CrearSolicitudCmd(String documento, String codigoProducto, BigDecimal montoInicial, Moneda moneda) {
}
