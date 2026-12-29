package com.banca.tecnica.solicitudes.infrastructure.messaging;

import java.time.Instant;
import java.util.UUID;

/**
 * Mensaje {@code ProductoDesactivado} tal como lo consume ms-solicitudes (§9, COM-02).
 *
 * <p>Es la copia propia del consumidor: no comparte clase con el {@code Evento} de
 * ms-productos (sin librería compartida, PA-01). El JSON del topic trae exactamente estos
 * cuatro campos, con {@code ocurridoEn} en texto ISO-8601, y se deserializa con el
 * {@code JsonDeserializer} de Spring Kafka sin cabeceras de tipo
 * ({@code spring.json.value.default.type} apunta a este record y
 * {@code spring.json.use.type.headers} está desactivado en {@code application.yml}).</p>
 *
 * @param id            identificador del evento: es el id del producto que se desactivó, el
 *                       único UUID que trae el mensaje (ms-productos publica
 *                       {@code Evento(producto.id(), ...)}). Es la clave de la idempotencia
 *                       (PA-04) y el valor que se guarda en {@code evento_procesado.producto_id}
 * @param codigoProducto código del producto que se desactivó; las PENDIENTE de ese código
 *                       pasan a RECHAZADA con motivo {@code PRODUCTO_DESACTIVADO}
 * @param ocurridoEn    instante en que el producto se desactivó (texto ISO-8601 en el JSON)
 * @param correlationId identificador de correlación que se escribe en el MDC (PA-07)
 */
public record EventoProductoDesactivado(UUID id, String codigoProducto, Instant ocurridoEn, String correlationId) {
}
