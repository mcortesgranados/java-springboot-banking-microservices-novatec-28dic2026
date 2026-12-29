package com.banca.tecnica.productos.domain.model;

import com.banca.tecnica.productos.domain.exception.DatosInvalidosException;

import java.math.BigDecimal;
import java.math.RoundingMode;
import java.util.Objects;

/**
 * Importe de dinero (RN-02): no negativo, dos decimales y {@link RoundingMode#HALF_UP}.
 * Es la copia de ms-productos; ms-solicitudes tiene la suya (sin librería compartida).
 */
public final class Monto {

    private static final BigDecimal CERO = new BigDecimal("0.00");

    private final BigDecimal importe;

    public Monto(BigDecimal importe) {
        if (importe == null) {
            throw new DatosInvalidosException("El monto mínimo es obligatorio.");
        }
        BigDecimal redondeado = importe.setScale(2, RoundingMode.HALF_UP);
        if (redondeado.compareTo(CERO) < 0) {
            throw new DatosInvalidosException("El monto mínimo no puede ser negativo.");
        }
        this.importe = redondeado;
    }

    public BigDecimal importe() {
        return importe;
    }

    /** true si este importe es estrictamente mayor que el indicado. */
    public boolean esMayorQue(Monto otro) {
        return importe.compareTo(otro.importe) > 0;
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
