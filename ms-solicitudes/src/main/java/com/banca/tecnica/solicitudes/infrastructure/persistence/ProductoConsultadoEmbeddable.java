package com.banca.tecnica.solicitudes.infrastructure.persistence;

import jakarta.persistence.Column;
import jakarta.persistence.Embeddable;

import java.math.BigDecimal;

/**
 * Componente incrustado de la instantánea {@code ProductoConsultado} dentro de la fila de
 * {@code solicitud} (§8.2; figura 2 del modelo de datos). Las cinco columnas son anulables y
 * van juntas: o están todas o no está ninguna ({@code ck_solicitud_instantanea}), y solo
 * faltan cuando el motivo es {@code PRODUCTO_NO_EXISTE} ({@code ck_solicitud_sin_producto}).
 * Con todas nulas Hibernate devuelve {@code null} para el componente completo.
 *
 * <p>Los nombres de columna ({@code producto_nombre}, {@code producto_moneda},
 * {@code producto_monto_minimo}, {@code producto_tasa_anual} y {@code producto_activo}) se
 * fijan con {@code @AttributeOverrides} en {@link SolicitudEntity}. El {@code codigo} de la
 * instantánea no tiene columna propia: es {@code codigo_producto} y se reconstruye al leer.</p>
 */
@Embeddable
public class ProductoConsultadoEmbeddable {

    @Column(nullable = true)
    private String nombre;

    @Column(nullable = true)
    private String moneda;

    @Column(nullable = true)
    private BigDecimal montoMinimo;

    @Column(nullable = true)
    private BigDecimal tasaAnual;

    @Column(nullable = true)
    private Boolean activo;

    /** Constructor que exige JPA. No se usa en el código de la aplicación. */
    protected ProductoConsultadoEmbeddable() {
    }

    public ProductoConsultadoEmbeddable(String nombre, String moneda, BigDecimal montoMinimo, BigDecimal tasaAnual,
                                        Boolean activo) {
        this.nombre = nombre;
        this.moneda = moneda;
        this.montoMinimo = montoMinimo;
        this.tasaAnual = tasaAnual;
        this.activo = activo;
    }

    public String getNombre() {
        return nombre;
    }

    public String getMoneda() {
        return moneda;
    }

    public BigDecimal getMontoMinimo() {
        return montoMinimo;
    }

    public BigDecimal getTasaAnual() {
        return tasaAnual;
    }

    public Boolean getActivo() {
        return activo;
    }
}
