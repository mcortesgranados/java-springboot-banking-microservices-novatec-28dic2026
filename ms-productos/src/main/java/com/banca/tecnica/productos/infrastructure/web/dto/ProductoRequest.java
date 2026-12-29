package com.banca.tecnica.productos.infrastructure.web.dto;

import com.banca.tecnica.productos.domain.model.EstadoProducto;
import com.banca.tecnica.productos.domain.model.Moneda;
import com.banca.tecnica.productos.domain.model.TipoProducto;
import jakarta.validation.constraints.DecimalMax;
import jakarta.validation.constraints.DecimalMin;
import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.NotNull;
import jakarta.validation.constraints.Pattern;
import jakarta.validation.constraints.Size;

import java.math.BigDecimal;

/**
 * Cuerpo de {@code POST /api/productos} (§5.1). Las validaciones de Jakarta rechazan lo
 * obvio con 400 DATOS_INVALIDOS antes de llegar al dominio; el dominio vuelve a validar
 * (objetos de valor) porque es la fuente de verdad.
 */
public record ProductoRequest(
        @NotBlank @Size(min = 2, max = 20) @Pattern(regexp = "[A-Z0-9][A-Z0-9-]*") String codigo,
        @NotBlank @Size(max = 120) String nombre,
        @NotNull TipoProducto tipo,
        @NotBlank @Size(max = 500) String descripcion,
        @NotNull @DecimalMin("0.00") @DecimalMax("100.00") BigDecimal tasaAnual,
        @NotNull @DecimalMin("0.00") BigDecimal montoMinimo,
        @NotNull Moneda moneda,
        @NotNull EstadoProducto estado) {
}
