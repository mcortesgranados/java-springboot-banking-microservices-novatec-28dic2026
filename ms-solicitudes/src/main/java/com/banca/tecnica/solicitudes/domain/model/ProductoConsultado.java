package com.banca.tecnica.solicitudes.domain.model;

import java.math.BigDecimal;

/**
 * Instantánea inmutable del producto que devolvió el catálogo al crear o al revalidar la
 * solicitud (§4.2, COM-01). No es una referencia viva: {@code moneda} es el texto que trajo
 * el catálogo ({@code COP}, {@code USD}) y el importe mínimo y la tasa vienen con dos
 * decimales. Puede ser {@code null} cuando el motivo es {@code PRODUCTO_NO_EXISTE}.
 */
public record ProductoConsultado(String codigo, String nombre, String moneda, BigDecimal montoMinimo,
                                 BigDecimal tasaAnual, boolean activo) {

    /** true si el importe es mayor o igual que el mínimo: el importe exacto al mínimo cubre. */
    public boolean cubreMonto(BigDecimal importe) {
        return importe != null && montoMinimo != null && importe.compareTo(montoMinimo) >= 0;
    }

    /** Compara la moneda pedida con el texto que trajo el catálogo ({@code moneda.name()}). */
    public boolean monedaCoincide(Moneda monedaPedida) {
        return monedaPedida != null && monedaPedida.name().equals(moneda);
    }
}
