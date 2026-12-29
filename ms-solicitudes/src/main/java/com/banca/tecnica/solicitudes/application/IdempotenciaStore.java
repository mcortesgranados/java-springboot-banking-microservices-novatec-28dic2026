package com.banca.tecnica.solicitudes.application;

import com.banca.tecnica.solicitudes.infrastructure.persistence.EventoProcesadoRepository;
import org.springframework.stereotype.Component;
import org.springframework.transaction.annotation.Transactional;

import java.time.Instant;
import java.util.UUID;

/**
 * Tienda de idempotencia del consumo de {@code ProductoDesactivado} (§7.3, PA-04): decide en
 * la base si el evento es nuevo y solo entonces ejecuta la acción.
 *
 * <p>La decisión es un {@code INSERT ... ON CONFLICT (evento_id) DO NOTHING} sobre
 * {@code evento_procesado} ({@link EventoProcesadoRepository#insertarSiNoExiste}): devuelve 1
 * si el evento no estaba y 0 si ya estaba. No se consulta antes ni se captura la excepción de
 * clave primaria: en PostgreSQL un INSERT que viola la PK aborta la transacción en curso y el
 * UPDATE de las pendientes ya no podría ejecutarse; con {@code ON CONFLICT} la transacción
 * sigue viva y es la base la que decide, sin ventana de carrera.</p>
 *
 * <p>{@code @Transactional} con propagación REQUIRED: llamada desde el listener del evento
 * (que ya abrió transacción) se une a ella, y así el INSERT en {@code evento_procesado} y el
 * UPDATE de las pendientes se confirman juntos o no se confirma ninguno. La firma lleva
 * {@code productoId} porque {@code evento_procesado.producto_id} es NOT NULL y el almacén es
 * quien inserta la fila (§16.1).</p>
 */
@Component
public class IdempotenciaStore {

    private final EventoProcesadoRepository repositorio;

    public IdempotenciaStore(EventoProcesadoRepository repositorio) {
        this.repositorio = repositorio;
    }

    /**
     * Registra el evento y, solo si es la primera vez que llega, ejecuta la acción en la misma
     * transacción.
     *
     * @return {@code true} si el evento era nuevo y la acción se ejecutó; {@code false} si ya
     *         se había procesado (la acción no se ejecuta y no se toca nada)
     */
    @Transactional
    public boolean procesarUnaVez(UUID eventoId, UUID productoId, Runnable accion) {
        int insertadas = repositorio.insertarSiNoExiste(eventoId, productoId, Instant.now());
        if (insertadas == 0) {
            return false;
        }
        accion.run();
        return true;
    }
}
