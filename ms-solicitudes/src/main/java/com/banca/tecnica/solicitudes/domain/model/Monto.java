package com.banca.tecnica.solicitudes.domain.model;

import com.banca.tecnica.solicitudes.domain.exception.DatosInvalidosException;

import java.math.BigDecimal;
import java.math.RoundingMode;
import java.util.Objects;

/**
 * Importe de dinero (RN-02): no negativo, dos decimales y {@link RoundingMode#HALF_UP}.
 * Copia propia de ms-solicitudes; no se comparte librería con ms-productos (PA-01).
 */
public final class Monto {

    private static final BigDecimal CERO = new BigDecimal("0.00");

    private final BigDecimal importe;

    public Monto(BigDecimal importe) {
        if (importe == null) {
            throw new DatosInvalidosException("El monto inicial es obligatorio.");
        }
        BigDecimal redondeado = importe.setScale(2, RoundingMode.HALF_UP);
        if (redondeado.compareTo(CERO) < 0) {
            throw new DatosInvalidosException("El monto inicial no puede ser negativo.");
        }
        this.importe = redondeado;
    }

    public BigDecimal importe() {
        return importe;
    }

    /** Suma de dos montos; el resultado se valida como cualquier Monto. */
    public Monto sumar(Monto otro) {
        return new Monto(importe.add(otro.importe));
    }

    @Override
    public boolean equals(Object otro) {
        if (this == otro) {
            return true;
        }
        if (!(otro instanceof Monto)) {
            return false;
        }
        return importe.compareTo(((Monto) otro).importe) == 0;
    }

    @Override
    public int hashCode() {
        return Objects.hash(importe.stripTrailingZeros());
    }

    @Override
    public String toString() {
        return importe.toPlainString();
    }
}
