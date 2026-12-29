package com.banca.tecnica.solicitudes.domain.exception;

import org.springframework.http.HttpStatus;

/** 400 DATOS_INVALIDOS: valor que un objeto de valor o una regla de entrada rechazan. */
public class DatosInvalidosException extends ErrorDeNegocio {

    public DatosInvalidosException(String mensaje) {
        super("DATOS_INVALIDOS", mensaje, HttpStatus.BAD_REQUEST);
    }
}
