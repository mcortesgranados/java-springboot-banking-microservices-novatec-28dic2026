package com.banca.tecnica.solicitudes.infrastructure.web.dto;

/**
 * Cuerpo de error de la API (§3.2): {@code codigo} estable, {@code mensaje} en español y
 * {@code correlationId} de la petición. Es el mismo objeto para el 400, el 404, los 409,
 * el 503 y los errores de validación de entrada.
 */
public record ErrorRespuesta(String codigo, String mensaje, String correlationId) {
}
