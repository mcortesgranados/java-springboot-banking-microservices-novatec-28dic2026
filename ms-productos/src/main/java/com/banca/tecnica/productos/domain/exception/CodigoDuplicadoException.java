package com.banca.tecnica.productos.domain.exception;

import org.springframework.http.HttpStatus;

/** 409 CODIGO_DUPLICADO: alta con un código ya registrado (RN-01). */
public class CodigoDuplicadoException extends ErrorDeNegocio {

    public CodigoDuplicadoException(String codigo) {
        super("CODIGO_DUPLICADO", "Ya existe un producto con el código " + codigo + ".", HttpStatus.CONFLICT);
    }
}
