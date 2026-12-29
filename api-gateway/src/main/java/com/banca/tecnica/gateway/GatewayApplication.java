package com.banca.tecnica.gateway;

import org.springframework.boot.SpringApplication;
import org.springframework.boot.autoconfigure.SpringBootApplication;

/**
 * Arranque del API Gateway (§1, §2.2). Escanea {@code com.banca.tecnica.gateway} completo:
 * las rutas viven en {@code application.yml} (RutasGateway) y la seguridad llega en F10-T2.
 */
@SpringBootApplication
public class GatewayApplication {

    public static void main(String[] args) {
        SpringApplication.run(GatewayApplication.class, args);
    }
}
