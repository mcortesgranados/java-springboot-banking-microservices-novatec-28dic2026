package com.banca.tecnica.productos.domain.model;

import java.math.BigDecimal;

/**
 * Criterios del listado paginado del catálogo (PRD-03, §5.3). Todos son opcionales:
 * un campo nulo no añade predicado.
 */
public record FiltroProducto(
        TipoProducto tipo,
        EstadoProducto estado,
        BigDecimal tasaMin,
        BigDecimal tasaMax) {

    /** Filtro vacío: sin criterios. */
    public static FiltroProducto vacio() {
        return new FiltroProducto(null, null, null, null);
    }

    /** Devuelve una copia con el estado indicado. */
    public FiltroProducto conEstado(EstadoProducto otro) {
        return new FiltroProducto(tipo, otro, tasaMin, tasaMax);
    }
}
