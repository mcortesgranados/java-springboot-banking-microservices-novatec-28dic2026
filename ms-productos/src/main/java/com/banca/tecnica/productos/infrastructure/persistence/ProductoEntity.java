package com.banca.tecnica.productos.infrastructure.persistence;

import com.banca.tecnica.productos.domain.model.EstadoProducto;
import com.banca.tecnica.productos.domain.model.Moneda;
import com.banca.tecnica.productos.domain.model.TipoProducto;
import jakarta.persistence.Column;
import jakarta.persistence.Entity;
import jakarta.persistence.EnumType;
import jakarta.persistence.Enumerated;
import jakarta.persistence.Id;
import jakarta.persistence.Table;
import jakarta.persistence.Version;

import java.math.BigDecimal;
import java.time.Instant;
import java.util.UUID;

/**
 * Fila de la tabla {@code producto} (§8.2). Es la única clase con anotaciones JPA del
 * catálogo: el agregado {@code Producto} no las conoce y {@link ProductoMapper} hace de puente.
 *
 * <p>{@code codigo} y {@code tipo} van con {@code updatable = false} (RN-01: no cambian);
 * {@code version} es la columna del bloqueo optimista y la gestiona Hibernate.</p>
 */
@Entity
@Table(name = "producto")
public class ProductoEntity {

    @Id
    @Column(name = "id", nullable = false)
    private UUID id;

    @Column(name = "codigo", nullable = false, length = 20, updatable = false)
    private String codigo;

    @Column(name = "nombre", nullable = false, length = 120)
    private String nombre;

    @Enumerated(EnumType.STRING)
    @Column(name = "tipo", nullable = false, length = 20, updatable = false)
    private TipoProducto tipo;

    @Column(name = "descripcion", nullable = false, length = 500)
    private String descripcion;

    @Column(name = "tasa_anual", nullable = false, precision = 5, scale = 2)
    private BigDecimal tasaAnual;

    @Column(name = "monto_minimo", nullable = false, precision = 19, scale = 2)
    private BigDecimal montoMinimo;

    @Enumerated(EnumType.STRING)
    @Column(name = "moneda", nullable = false, length = 3)
    private Moneda moneda;

    @Enumerated(EnumType.STRING)
    @Column(name = "estado", nullable = false, length = 10)
    private EstadoProducto estado;

    @Column(name = "creado_en", nullable = false, updatable = false)
    private Instant creadoEn;

    @Column(name = "actualizado_en", nullable = false)
    private Instant actualizadoEn;

    @Version
    @Column(name = "version", nullable = false)
    private long version;

    /** Constructor que exige JPA. No se usa en el código de la aplicación. */
    protected ProductoEntity() {
    }

    public ProductoEntity(UUID id, String codigo, String nombre, TipoProducto tipo, String descripcion,
                          BigDecimal tasaAnual, BigDecimal montoMinimo, Moneda moneda, EstadoProducto estado,
                          Instant creadoEn, Instant actualizadoEn, long version) {
        this.id = id;
        this.codigo = codigo;
        this.nombre = nombre;
        this.tipo = tipo;
        this.descripcion = descripcion;
        this.tasaAnual = tasaAnual;
        this.montoMinimo = montoMinimo;
        this.moneda = moneda;
        this.estado = estado;
        this.creadoEn = creadoEn;
        this.actualizadoEn = actualizadoEn;
        this.version = version;
    }

    public UUID getId() {
        return id;
    }

    public String getCodigo() {
        return codigo;
    }

    public String getNombre() {
        return nombre;
    }

    public TipoProducto getTipo() {
        return tipo;
    }

    public String getDescripcion() {
        return descripcion;
    }

    public BigDecimal getTasaAnual() {
        return tasaAnual;
    }

    public BigDecimal getMontoMinimo() {
        return montoMinimo;
    }

    public Moneda getMoneda() {
        return moneda;
    }

    public EstadoProducto getEstado() {
        return estado;
    }

    public Instant getCreadoEn() {
        return creadoEn;
    }

    public Instant getActualizadoEn() {
        return actualizadoEn;
    }

    public long getVersion() {
        return version;
    }
}
