package com.banca.tecnica.solicitudes.domain.model;

/**
 * Estado de la solicitud (§11.1): nace PENDIENTE y de ahí solo se sale a APROBADA o
 * RECHAZADA. Una vez en un estado final no admite más transiciones.
 */
public enum EstadoSolicitud {
    PENDIENTE,
    APROBADA,
    RECHAZADA;

    /** true si la solicitud ya está cerrada (APROBADA o RECHAZADA). */
    public boolean esFinal() {
        return this == APROBADA || this == RECHAZADA;
    }
}
