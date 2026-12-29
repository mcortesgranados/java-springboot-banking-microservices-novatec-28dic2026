package com.banca.tecnica.productos.infrastructure.web.dto;

import com.banca.tecnica.productos.domain.model.Moneda;
import jakarta.validation.constraints.DecimalMax;
import jakarta.validation.constraints.DecimalMin;
import jakarta.validation.constraints.Min;
import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.NotNull;
import jakarta.validation.constraints.Size;

import java.math.BigDecimal;

/**
 * Cuerpo de {@code PUT /api/productos/{codigo}} (§5.4). No lleva código, tipo ni estado:
 * por esta ruta no se cambian (RN-01, UC-04). {@code version} es la que devolvió la última
 * lectura; sin ella la petición es inválida.
 */
public record ProductoActualizarRequest(
        @NotBlank @Size(max = 120) String nombre,
        @NotBlank @Size(max = 500) String descripcion,
        @NotNull @DecimalMin("0.00") @DecimalMax("100.00") BigDecimal tasaAnual,
        @NotNull @DecimalMin("0.00") BigDecimal montoMinimo,
        @NotNull Moneda moneda,
        @NotNull @Min(0) Long version) {
}
