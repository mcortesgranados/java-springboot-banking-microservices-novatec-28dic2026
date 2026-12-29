package com.banca.tecnica.solicitudes.domain.model;

import com.banca.tecnica.solicitudes.domain.exception.DatosInvalidosException;

import java.util.Objects;
import java.util.regex.Pattern;

/**
 * Documento del cliente (§4.2, §6.2): inmutable, de 6 a 20 caracteres alfanuméricos.
 * Se guarda tal cual llega, sin normalizar: dos formatos del mismo documento son dos
 * clientes distintos para RN-05 (límite declarado en el modelo de datos).
 */
public final class DocumentoCliente {

    private static final Pattern PATRON = Pattern.compile("[A-Za-z0-9]{6,20}");
    private static final int MIN = 6;
    private static final int MAX = 20;

    private final String numero;

    public DocumentoCliente(String numero) {
        if (numero == null || numero.length() < MIN || numero.length() > MAX || !PATRON.matcher(numero).matches()) {
            throw new DatosInvalidosException(
                    "El documento del cliente debe tener de 6 a 20 caracteres alfanuméricos, sin espacios ni símbolos.");
        }
        this.numero = numero;
    }

    public String numero() {
        return numero;
    }

    @Override
    public boolean equals(Object otro) {
        if (this == otro) {
            return true;
        }
        if (!(otro instanceof DocumentoCliente)) {
            return false;
        }
        return numero.equals(((DocumentoCliente) otro).numero);
    }

    @Override
    public int hashCode() {
        return Objects.hash(numero);
    }

    @Override
    public String toString() {
        return numero;
    }
}
