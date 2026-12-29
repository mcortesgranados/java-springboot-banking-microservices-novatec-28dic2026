package com.banca.tecnica.solicitudes;

import org.springframework.boot.SpringApplication;
import org.springframework.boot.autoconfigure.SpringBootApplication;

/**
 * Arranque del microservicio de solicitudes (§2.2). Escanea
 * {@code com.banca.tecnica.solicitudes} completo: dominio (sin Spring), aplicación e
 * infraestructura (web, persistencia, cliente del catálogo, mensajería y configuración).
 */
@SpringBootApplication
public class SolicitudesApplication {

    public static void main(String[] args) {
        SpringApplication.run(SolicitudesApplication.class, args);
    }
}
