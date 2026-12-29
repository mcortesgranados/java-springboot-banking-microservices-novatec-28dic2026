package com.banca.tecnica.solicitudes.domain.exception;

import org.springframework.http.HttpStatus;

import java.util.UUID;

/** 404 SOLICITUD_NO_ENCONTRADA: no existe solicitud con ese id. */
public class SolicitudNoEncontradaException extends ErrorDeNegocio {

    public SolicitudNoEncontradaException(UUID id) {
        super("SOLICITUD_NO_ENCONTRADA", "No existe la solicitud " + id + ".", HttpStatus.NOT_FOUND);
    }
}
