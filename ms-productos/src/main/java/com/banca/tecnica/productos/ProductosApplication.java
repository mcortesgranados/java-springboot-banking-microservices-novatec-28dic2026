package com.banca.tecnica.productos;

import org.springframework.boot.SpringApplication;
import org.springframework.boot.autoconfigure.SpringBootApplication;

/**
 * Arranque del microservicio de productos (§2.2). Escanea {@code com.banca.tecnica.productos}
 * completo: dominio (sin Spring), aplicación e infraestructura (web, persistencia, mensajería,
 * configuración).
 */
@SpringBootApplication
public class ProductosApplication {

    public static void main(String[] args) {
        SpringApplication.run(ProductosApplication.class, args);
    }
}
