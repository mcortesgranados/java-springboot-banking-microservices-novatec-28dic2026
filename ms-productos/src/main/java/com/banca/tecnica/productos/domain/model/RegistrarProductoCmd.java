package com.banca.tecnica.productos.domain.model;

import java.math.BigDecimal;

/**
 * Datos de entrada del alta de un producto (PRD-01, §4.1).
 * El estado se recibe porque un producto puede nacer ACTIVO o INACTIVO.
 */
public record RegistrarProductoCmd(
        String codigo,
        String nombre,
        TipoProducto tipo,
        String descripcion,
        BigDecimal tasaAnual,
        BigDecimal montoMinimo,
        Moneda moneda,
        EstadoProducto estado) {
}
