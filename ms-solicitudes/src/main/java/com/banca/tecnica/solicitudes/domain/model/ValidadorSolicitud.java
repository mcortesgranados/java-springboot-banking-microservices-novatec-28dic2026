package com.banca.tecnica.solicitudes.domain.model;

import com.banca.tecnica.solicitudes.domain.exception.DatosInvalidosException;
import org.springframework.stereotype.Component;

import java.util.Optional;

/**
 * Servicio de dominio sin estado (§4.2, COM-01, RN-03): decide si la solicitud puede nacer
 * PENDIENTE o debe nacer RECHAZADA, y con qué motivo.
 *
 * <p>El orden es contrato y no detalle (diagrama 2 de clases y secuencia 2): el primer
 * motivo gana. 1) producto nulo (el catálogo respondió 404) → PRODUCTO_NO_EXISTE;
 * 2) inactivo → PRODUCTO_INACTIVO; 3) moneda distinta → MONEDA_NO_COINCIDE;
 * 4) importe por debajo del mínimo → MONTO_INSUFICIENTE. Vacío significa que todo cumple.</p>
 */
@Component
public class ValidadorSolicitud {

    public Optional<MotivoRechazo> validar(ProductoConsultado producto, Monto monto, Moneda moneda) {
        if (monto == null) {
            throw new DatosInvalidosException("El monto inicial es obligatorio.");
        }
        if (moneda == null) {
            throw new DatosInvalidosException("La moneda es obligatoria.");
        }
        if (producto == null) {
            return Optional.of(MotivoRechazo.PRODUCTO_NO_EXISTE);
        }
        if (!producto.activo()) {
            return Optional.of(MotivoRechazo.PRODUCTO_INACTIVO);
        }
        if (!producto.monedaCoincide(moneda)) {
            return Optional.of(MotivoRechazo.MONEDA_NO_COINCIDE);
        }
        if (!producto.cubreMonto(monto.importe())) {
            return Optional.of(MotivoRechazo.MONTO_INSUFICIENTE);
        }
        return Optional.empty();
    }
}
