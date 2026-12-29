package com.banca.tecnica.solicitudes.infrastructure.messaging;

import com.banca.tecnica.solicitudes.application.IdempotenciaStore;
import com.banca.tecnica.solicitudes.domain.port.in.GestionSolicitudesUseCase;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.slf4j.MDC;
import org.springframework.kafka.annotation.KafkaListener;
import org.springframework.stereotype.Component;
import org.springframework.transaction.annotation.Transactional;

/**
 * Adaptador de entrada del evento {@code ProductoDesactivado} (§7.3, §9, COM-02, PA-04):
 * escucha el topic {@code productos.eventos} en el grupo {@code ms-solicitudes} y rechaza las
 * solicitudes PENDIENTE del producto desactivado.
 *
 * <p>{@code @Transactional} abre la transacción que envuelve las dos escrituras: el INSERT en
 * {@code evento_procesado} que hace {@link IdempotenciaStore#procesarUnaVez} y el UPDATE
 * masivo que hace {@link GestionSolicitudesUseCase#rechazarPendientes}. Las dos se confirman
 * juntas o no se confirma ninguna; el offset se confirma cuando el método vuelve sin excepción,
 * es decir, después del commit, y si algo falla el consumidor reintenta el mismo evento, que la
 * idempotencia tolera.</p>
 *
 * <p>El {@code correlationId} del evento se escribe en el MDC para que las líneas de log de
 * este hilo lleven el identificador que venía desde ms-productos (PA-07) y se limpia en el
 * {@code finally}. El grupo se fija en la anotación y no depende del {@code group-id} del
 * YAML.</p>
 */
@Component
public class ProductoDesactivadoListener {

    /** Grupo de consumo del servicio (§9). */
    public static final String GRUPO = "ms-solicitudes";

    /** Clave del MDC que lee el patrón de log de {@code application.yml} (§3.4). */
    static final String MDC_CORRELATION_ID = "correlationId";

    private static final Logger log = LoggerFactory.getLogger(ProductoDesactivadoListener.class);

    private final GestionSolicitudesUseCase casoUso;
    private final IdempotenciaStore idempotencia;

    public ProductoDesactivadoListener(GestionSolicitudesUseCase casoUso, IdempotenciaStore idempotencia) {
        this.casoUso = casoUso;
        this.idempotencia = idempotencia;
    }

    @KafkaListener(topics = "${productos.eventos.topic}", groupId = GRUPO)
    @Transactional
    public void onProductoDesactivado(EventoProductoDesactivado evento) {
        if (evento == null) {
            log.warn("Evento nulo recibido en {}: se descarta sin tocar nada", GRUPO);
            return;
        }
        escribirCorrelationId(evento.correlationId());
        try {
            // El mensaje trae un solo UUID: el id del producto que se desactivó (ms-productos
            // publica Evento(producto.id(), codigo, ocurridoEn, correlationId), §9). Ese mismo
            // id hace de eventoId en la clave de idempotencia y de productoId en la fila.
            boolean nuevo = idempotencia.procesarUnaVez(evento.id(), evento.id(),
                    () -> casoUso.rechazarPendientes(evento.codigoProducto(), evento.id()));
            if (nuevo) {
                log.info("Evento {} aplicado: producto {} desactivado", evento.id(), evento.codigoProducto());
            } else {
                log.info("Evento {} repetido: ya estaba en evento_procesado, no se ejecuta el rechazo", evento.id());
            }
        } finally {
            MDC.remove(MDC_CORRELATION_ID);
        }
    }

    private static void escribirCorrelationId(String correlationId) {
        if (correlationId != null && !correlationId.isBlank()) {
            MDC.put(MDC_CORRELATION_ID, correlationId);
        }
    }
}
