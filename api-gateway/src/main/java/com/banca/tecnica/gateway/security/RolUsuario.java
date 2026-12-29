package com.banca.tecnica.gateway.security;

import java.util.Optional;

/**
 * Roles de la entrega (§3.3, diagrama de clases 5), copia local del gateway (PA-01: sin
 * libreria compartida). {@link #autoridad()} devuelve el nombre con prefijo {@code ROLE_},
 * igual que en los dos servicios.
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
