package com.banca.tecnica.gateway.web;

/**
 * Cuerpo unico de error del gateway (§3.2, RT-07): los mismos tres campos que responden los
 * servicios ({@code codigo}, {@code mensaje}, {@code correlationId}).
 */
public record ErrorRespuesta(String codigo, String mensaje, String correlationId) {
}
