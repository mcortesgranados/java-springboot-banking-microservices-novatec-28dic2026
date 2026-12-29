package com.banca.tecnica.solicitudes.domain.exception;

import org.springframework.http.HttpStatus;

/** 409 SOLICITUD_PENDIENTE_DUPLICADA: ya hay una PENDIENTE del mismo documento y producto (RN-05). */
public class SolicitudPendienteDuplicadaException extends ErrorDeNegocio {

    public SolicitudPendienteDuplicadaException() {
        super("SOLICITUD_PENDIENTE_DUPLICADA", "El cliente ya tiene una solicitud pendiente para este producto.",
                HttpStatus.CONFLICT);
    }
}
