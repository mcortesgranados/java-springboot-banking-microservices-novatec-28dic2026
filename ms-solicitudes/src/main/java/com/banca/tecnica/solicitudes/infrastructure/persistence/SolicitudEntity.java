package com.banca.tecnica.solicitudes.infrastructure.persistence;

import com.banca.tecnica.solicitudes.domain.model.EstadoSolicitud;
import com.banca.tecnica.solicitudes.domain.model.Moneda;
import com.banca.tecnica.solicitudes.domain.model.MotivoRechazo;
import jakarta.persistence.AttributeOverride;
import jakarta.persistence.AttributeOverrides;
import jakarta.persistence.Column;
import jakarta.persistence.Embedded;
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
 * Fila de la tabla {@code solicitud} (§8.2; figura 2 del modelo de datos). Es la única clase
 * con anotaciones JPA de las solicitudes: el agregado {@code Solicitud} no las conoce y
 * {@link SolicitudMapper} hace de puente.
 *
 * <p>La instantánea del producto va en un {@link ProductoConsultadoEmbeddable} con las cinco
 * columnas {@code producto_*} anulables; {@code documento}, {@code codigo_producto},
 * {@code monto_inicial} y {@code moneda} no cambian después del alta; {@code version} es la
 * columna del bloqueo optimista y la gestiona Hibernate (el UPDATE masivo la sube a mano).</p>
 */
@Entity
@Table(name = "solicitud")
public class SolicitudEntity {

    @Id
    @Column(name = "id", nullable = false)
    private UUID id;

    @Column(name = "documento", nullable = false, length = 20, updatable = false)
    private String documento;

    @Column(name = "codigo_producto", nullable = false, length = 20, updatable = false)
    private String codigoProducto;

    @Column(name = "monto_inicial", nullable = false, precision = 19, scale = 2, updatable = false)
    private BigDecimal montoInicial;

    @Enumerated(EnumType.STRING)
    @Column(name = "moneda", nullable = false, length = 3, updatable = false)
    private Moneda moneda;

    @Enumerated(EnumType.STRING)
    @Column(name = "estado", nullable = false, length = 10)
    private EstadoSolicitud estado;

    @Enumerated(EnumType.STRING)
    @Column(name = "motivo_rechazo", length = 32)
    private MotivoRechazo motivoRechazo;

    @Embedded
    @AttributeOverrides({
            @AttributeOverride(name = "nombre", column = @Column(name = "producto_nombre", length = 120)),
            @AttributeOverride(name = "moneda", column = @Column(name = "producto_moneda", length = 3)),
            @AttributeOverride(name = "montoMinimo", column = @Column(name = "producto_monto_minimo", precision = 19, scale = 2)),
            @AttributeOverride(name = "tasaAnual", column = @Column(name = "producto_tasa_anual", precision = 5, scale = 2)),
            @AttributeOverride(name = "activo", column = @Column(name = "producto_activo"))
    })
    private ProductoConsultadoEmbeddable producto;

    @Column(name = "creado_en", nullable = false, updatable = false)
    private Instant creadoEn;

    @Column(name = "actualizado_en", nullable = false)
    private Instant actualizadoEn;

    @Version
    @Column(name = "version", nullable = false)
    private long version;

    /** Constructor que exige JPA. No se usa en el código de la aplicación. */
    protected SolicitudEntity() {
    }

    public SolicitudEntity(UUID id, String documento, String codigoProducto, BigDecimal montoInicial, Moneda moneda,
                           EstadoSolicitud estado, MotivoRechazo motivoRechazo, ProductoConsultadoEmbeddable producto,
                           Instant creadoEn, Instant actualizadoEn, long version) {
        this.id = id;
        this.documento = documento;
        this.codigoProducto = codigoProducto;
        this.montoInicial = montoInicial;
        this.moneda = moneda;
        this.estado = estado;
        this.motivoRechazo = motivoRechazo;
        this.producto = producto;
        this.creadoEn = creadoEn;
        this.actualizadoEn = actualizadoEn;
        this.version = version;
    }

    public UUID getId() {
        return id;
    }

    public String getDocumento() {
        return documento;
    }

    public String getCodigoProducto() {
        return codigoProducto;
    }

    public BigDecimal getMontoInicial() {
        return montoInicial;
    }

    public Moneda getMoneda() {
        return moneda;
    }

    public EstadoSolicitud getEstado() {
        return estado;
    }

    public MotivoRechazo getMotivoRechazo() {
        return motivoRechazo;
    }

    public ProductoConsultadoEmbeddable getProducto() {
        return producto;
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
