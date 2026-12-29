package com.banca.tecnica.productos.domain.port.out;

import java.time.Instant;
import java.util.UUID;

/**
 * Mensaje de salida {@code ProductoDesactivado} (§4.1, §9): id del evento, código del producto,
 * instante y correlationId. No lleva el agregado; es el JSON que viaja a {@code productos.eventos}.
 */
public record Evento(UUID id, String codigoProducto, Instant ocurridoEn, String correlationId) {
}
