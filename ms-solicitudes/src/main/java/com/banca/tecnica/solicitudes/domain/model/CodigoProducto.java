package com.banca.tecnica.solicitudes.domain.model;

import com.banca.tecnica.solicitudes.domain.exception.DatosInvalidosException;

import java.util.Objects;
import java.util.regex.Pattern;

/**
 * Código de negocio del producto (RN-01): inmutable, de 2 a 20 caracteres, con el
 * patrón [A-Z0-9][A-Z0-9-]*. Copia propia de ms-solicitudes con las mismas reglas que el
 * catálogo; es la clave con la que la solicitud nombra al producto.
 */
public final class CodigoProducto {

    private static final Pattern PATRON = Pattern.compile("[A-Z0-9][A-Z0-9-]*");
    private static final int MIN = 2;
    private static final int MAX = 20;

    private final String valor;

    public CodigoProducto(String valor) {
        if (valor == null || valor.length() < MIN || valor.length() > MAX || !PATRON.matcher(valor).matches()) {
            throw new DatosInvalidosException(
                    "El código del producto debe tener de 2 a 20 caracteres y solo admite letras mayúsculas, dígitos o guion.");
        }
        this.valor = valor;
    }

    public String valor() {
        return valor;
    }

    @Override
    public boolean equals(Object otro) {
        if (this == otro) {
            return true;
        }
        if (!(otro instanceof CodigoProducto)) {
            return false;
        }
        return valor.equals(((CodigoProducto) otro).valor);
    }

    @Override
    public int hashCode() {
        return Objects.hash(valor);
    }

    @Override
    public String toString() {
        return valor;
    }
}
