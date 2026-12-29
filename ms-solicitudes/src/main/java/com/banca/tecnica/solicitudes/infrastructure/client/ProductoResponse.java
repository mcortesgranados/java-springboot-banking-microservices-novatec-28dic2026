package com.banca.tecnica.solicitudes.infrastructure.client;

import com.fasterxml.jackson.annotation.JsonIgnoreProperties;

import java.math.BigDecimal;

/**
 * Lo que ms-solicitudes lee de la respuesta de {@code GET /api/productos/{codigo}} (§5.2).
 * Es una copia propia con los campos que necesita la instantánea: el resto del
 * {@code ProductoResponse} del catálogo (id, tipo, descripcion, fechas, version) se ignora.
 * {@code estado} es {@code ACTIVO} o {@code INACTIVO} en el contrato del catálogo.
 */
@JsonIgnoreProperties(ignoreUnknown = true)
public record ProductoResponse(String codigo, String nombre, String moneda, BigDecimal montoMinimo,
                               BigDecimal tasaAnual, String estado) {
}
