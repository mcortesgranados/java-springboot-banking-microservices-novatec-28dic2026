package com.banca.tecnica.solicitudes.infrastructure.persistence;

import jakarta.persistence.Column;
import jakarta.persistence.Entity;
import jakarta.persistence.Id;
import jakarta.persistence.Table;

import java.time.Instant;
import java.util.UUID;

/**
 * Fila de la tabla {@code evento_procesado} (§8.2): un evento {@code ProductoDesactivado} ya
 * aplicado, identificado por su {@code evento_id} (PA-04). La fila no se inserta con
 * {@code save()} sino con la consulta nativa {@link EventoProcesadoRepository#insertarSiNoExiste},
 * que es la que decide en la base si el evento es nuevo.
 */
@Entity
@Table(name = "evento_procesado")
public class EventoProcesado {

    @Id
    @Column(name = "evento_id", nullable = false)
    private UUID eventoId;

    @Column(name = "producto_id", nullable = false)
    private UUID productoId;

    @Column(name = "procesado_en", nullable = false)
    private Instant procesadoEn;

    /** Constructor que exige JPA. No se usa en el código de la aplicación. */
    protected EventoProcesado() {
    }

    public EventoProcesado(UUID eventoId, UUID productoId, Instant procesadoEn) {
        this.eventoId = eventoId;
        this.productoId = productoId;
        this.procesadoEn = procesadoEn;
    }

    public UUID getEventoId() {
        return eventoId;
    }

    public UUID getProductoId() {
        return productoId;
    }

    public Instant getProcesadoEn() {
        return procesadoEn;
    }
}
