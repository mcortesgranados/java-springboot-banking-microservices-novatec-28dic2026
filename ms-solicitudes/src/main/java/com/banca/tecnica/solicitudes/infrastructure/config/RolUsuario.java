package com.banca.tecnica.solicitudes.infrastructure.config;

import java.util.Optional;

/**
 * Roles de la entrega (§3.3, diagrama de clases 5). {@link #autoridad()} devuelve el nombre
 * con prefijo {@code ROLE_}, que es lo que espera {@code hasRole()} de Spring Security.
 */
public enum RolUsuario {
    ADMINISTRADOR,
    ASESOR,
    CLIENTE;

    public String autoridad() {
        return "ROLE_" + name();
    }

    /** Busca un rol por el texto de la claim {@code roles}; un valor desconocido se ignora. */
    public static Optional<RolUsuario> de(String nombre) {
        if (nombre == null) {
            return Optional.empty();
        }
        for (RolUsuario rol : values()) {
            if (rol.name().equals(nombre)) {
                return Optional.of(rol);
            }
        }
        return Optional.empty();
    }
}
