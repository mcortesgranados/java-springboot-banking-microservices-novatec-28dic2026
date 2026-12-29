package com.banca.tecnica.productos.infrastructure.web.dto;

import com.banca.tecnica.productos.domain.model.EstadoProducto;
import com.banca.tecnica.productos.domain.model.Moneda;
import com.banca.tecnica.productos.domain.model.TipoProducto;

import java.math.BigDecimal;
import java.time.Instant;
import java.util.UUID;

/**
 * Representación pública de un producto (§5.1): los doce campos con los nombres del
 * contrato, importes y tasa con dos decimales y fechas ISO-8601.
 */
public record ProductoResponse(
        UUID id,
        String codigo,
        String nombre,
        TipoProducto tipo,
        String descripcion,
        BigDecimal tasaAnual,
        BigDecimal montoMinimo,
        Moneda moneda,
        EstadoProducto estado,
        Instant creadoEn,
        Instant actualizadoEn,
        long version) {
}
