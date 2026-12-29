package com.banca.tecnica.solicitudes.infrastructure.web.dto;

import com.banca.tecnica.solicitudes.domain.model.Moneda;
import jakarta.validation.constraints.DecimalMin;
import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.NotNull;
import jakarta.validation.constraints.Pattern;
import jakarta.validation.constraints.Size;

import java.math.BigDecimal;

/**
 * Cuerpo de {@code POST /api/solicitudes} (§5.6, §6.2). Las validaciones de Jakarta rechazan
 * lo obvio con 400 DATOS_INVALIDOS antes de llegar al dominio; el dominio vuelve a validar
 * (objetos de valor) porque es la fuente de verdad. La moneda no se compara con la del
 * producto aquí: si no coincide, la solicitud nace RECHAZADA con MONEDA_NO_COINCIDE.
 */
public record CrearSolicitudRequest(
        @NotBlank @Size(min = 6, max = 20) @Pattern(regexp = "[A-Za-z0-9]{6,20}") String documento,
        @NotBlank @Size(min = 2, max = 20) @Pattern(regexp = "[A-Z0-9][A-Z0-9-]*") String codigoProducto,
        @NotNull @DecimalMin("0.00") BigDecimal montoInicial,
        @NotNull Moneda moneda) {
}
