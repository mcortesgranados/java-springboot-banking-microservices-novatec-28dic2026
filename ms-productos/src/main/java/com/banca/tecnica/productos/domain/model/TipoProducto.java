package com.banca.tecnica.productos.domain.model;

/**
 * Tipos de producto del catálogo y la regla de moneda de RN-03:
 * un producto en USD solo puede ser cuenta de ahorros o CDT.
 */
public enum TipoProducto {
    CUENTA_AHORROS,
    CUENTA_CORRIENTE,
    CDT,
    TARJETA_CREDITO,
    CREDITO_CONSUMO;

    /** true si este tipo admite la moneda indicada (RN-03). */
    public boolean admite(Moneda moneda) {
        if (moneda == null) {
            return false;
        }
        if (moneda == Moneda.COP) {
            return true;
        }
        return this == CUENTA_AHORROS || this == CDT;
    }
}
