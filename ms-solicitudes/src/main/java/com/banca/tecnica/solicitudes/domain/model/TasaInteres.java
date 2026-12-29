package com.banca.tecnica.solicitudes.domain.model;

import com.banca.tecnica.solicitudes.domain.exception.DatosInvalidosException;

import java.math.BigDecimal;
import java.math.RoundingMode;
import java.util.Objects;

/**
 * Tasa anual en porcentaje (RN-02): entre 0 y 100, con dos decimales y
 * {@link RoundingMode#HALF_UP}. Copia propia de ms-solicitudes con las reglas del
 * catálogo; la instantánea {@link ProductoConsultado} guarda la tasa como BigDecimal y
 * este objeto existe para validar un valor de tasa cuando haga falta.
 */
public final class TasaInteres {

    private static final BigDecimal CERO = new BigDecimal("0.00");
    private static final BigDecimal CIEN = new BigDecimal("100.00");

    private final BigDecimal porcentaje;

    public TasaInteres(BigDecimal valor) {
        if (valor == null) {
            throw new DatosInvalidosException("La tasa anual es obligatoria.");
        }
        BigDecimal redondeado = valor.setScale(2, RoundingMode.HALF_UP);
        if (redondeado.compareTo(CERO) < 0 || redondeado.compareTo(CIEN) > 0) {
            throw new DatosInvalidosException("La tasa anual debe estar entre 0 y 100.");
        }
        this.porcentaje = redondeado;
    }

    public BigDecimal valor() {
        return porcentaje;
    }

    @Override
    public boolean equals(Object otro) {
        if (this == otro) {
            return true;
        }
        if (!(otro instanceof TasaInteres)) {
            return false;
        }
        return porcentaje.compareTo(((TasaInteres) otro).porcentaje) == 0;
    }

    @Override
    public int hashCode() {
        return Objects.hash(porcentaje.stripTrailingZeros());
    }

    @Override
    public String toString() {
        return porcentaje.toPlainString() + " %";
    }
}
