package com.banca.tecnica.solicitudes.domain.exception;

import org.springframework.http.HttpStatus;

/**
 * 409 VERSION_DESACTUALIZADA: dos asesores aprueban a la vez (o el evento de desactivación
 * compite por la misma fila) y la segunda escritura choca con {@code version} (§7.2).
 */
public class VersionDesactualizadaException extends ErrorDeNegocio {

    public VersionDesactualizadaException() {
        super("VERSION_DESACTUALIZADA", "La solicitud cambió mientras se procesaba: vuelva a consultarla.",
                HttpStatus.CONFLICT);
    }
}
