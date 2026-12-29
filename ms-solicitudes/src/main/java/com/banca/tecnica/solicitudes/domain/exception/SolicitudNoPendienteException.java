package com.banca.tecnica.solicitudes.domain.exception;

import org.springframework.http.HttpStatus;

/** 409 SOLICITUD_NO_PENDIENTE: aprobar o rechazar una solicitud que ya está APROBADA o RECHAZADA. */
public class SolicitudNoPendienteException extends ErrorDeNegocio {

    public SolicitudNoPendienteException() {
        super("SOLICITUD_NO_PENDIENTE", "Solo se puede aprobar una solicitud pendiente.", HttpStatus.CONFLICT);
    }
}
