package com.banca.tecnica.productos.domain.model;

import java.math.BigDecimal;

/**
 * Datos de entrada de la actualización de un producto (§4.1, §5.4).
 * No lleva código, tipo ni estado: por esta ruta no se cambian (RN-01, UC-04).
 * {@code version} es la que devolvió la última lectura; la compara el caso de uso.
 */
public record ActualizarProductoCmd(
        String nombre,
        String descripcion,
        BigDecimal tasaAnual,
        BigDecimal montoMinimo,
        Moneda moneda,
        long version) {
}
