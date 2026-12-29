package com.banca.tecnica.solicitudes.domain.exception;

import org.springframework.http.HttpStatus;

/** 503 CATALOGO_NO_DISPONIBLE: el catálogo no respondió (timeout, 5xx, circuito abierto) (COM-03). */
public class CatalogoNoDisponibleException extends ErrorDeNegocio {

    public CatalogoNoDisponibleException() {
        super("CATALOGO_NO_DISPONIBLE", "El catálogo de productos no está disponible. Intente de nuevo en unos minutos.",
                HttpStatus.SERVICE_UNAVAILABLE);
    }
}
