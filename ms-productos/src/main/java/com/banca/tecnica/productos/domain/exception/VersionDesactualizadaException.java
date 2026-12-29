package com.banca.tecnica.productos.domain.exception;

import org.springframework.http.HttpStatus;

/** 409 VERSION_DESACTUALIZADA: el {@code version} enviado no es el actual (bloqueo optimista). */
public class VersionDesactualizadaException extends ErrorDeNegocio {

    public VersionDesactualizadaException() {
        super("VERSION_DESACTUALIZADA", "El producto cambió desde que lo leyó: vuelva a consultarlo.", HttpStatus.CONFLICT);
    }
}
