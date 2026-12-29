package com.banca.tecnica.solicitudes.domain.exception;

import org.springframework.http.HttpStatus;

/**
 * Base de las excepciones de negocio de ms-solicitudes (§3.2): cada una lleva el código
 * estable que ve el cliente, el mensaje en español y el estado HTTP con el que responde el
 * manejador. Es una copia propia, sin librería compartida con ms-productos (PA-01).
 * El 401 y el 403 no están aquí: los produce la cadena de seguridad.
 */
public abstract class ErrorDeNegocio extends RuntimeException {

    private final String codigo;
    private final HttpStatus httpStatus;

    protected ErrorDeNegocio(String codigo, String mensaje, HttpStatus httpStatus) {
        super(mensaje);
        this.codigo = codigo;
        this.httpStatus = httpStatus;
    }

    public String codigo() {
        return codigo;
    }

    public String mensaje() {
        return getMessage();
    }

    public HttpStatus httpStatus() {
        return httpStatus;
    }
}
