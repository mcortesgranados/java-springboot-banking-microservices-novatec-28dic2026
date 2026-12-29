package com.banca.tecnica.productos.infrastructure.messaging;

import com.banca.tecnica.productos.domain.port.out.Evento;
import com.banca.tecnica.productos.domain.port.out.ProductoEventoPublisher;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.kafka.core.KafkaTemplate;
import org.springframework.stereotype.Component;
import org.springframework.transaction.support.TransactionSynchronization;
import org.springframework.transaction.support.TransactionSynchronizationManager;

/**
 * Publicador del aviso {@code ProductoDesactivado} (§9, COM-02, PA-04). Envía con
 * {@code KafkaTemplate<String, Evento>} al topic de {@code productos.eventos.topic} y usa
 * {@code codigoProducto} como clave de partición.
 *
 * <p>Si hay una transacción activa (la de {@code GestionProductosServicio.desactivar}), el
 * envío se registra para que salga en {@code afterCommit}: un rollback no deja avisos
 * publicados. Sin transacción, envía en el momento.</p>
 */
@Component
public class KafkaEventoPublisher implements ProductoEventoPublisher {

    private final KafkaTemplate<String, Evento> kafkaTemplate;
    private final String topic;

    public KafkaEventoPublisher(KafkaTemplate<String, Evento> kafkaTemplate,
                                @Value("${productos.eventos.topic}") String topic) {
        this.kafkaTemplate = kafkaTemplate;
        this.topic = topic;
    }

    @Override
    public void publicar(Evento evento) {
        Runnable envio = () -> kafkaTemplate.send(topic, evento.codigoProducto(), evento);
        if (TransactionSynchronizationManager.isSynchronizationActive()) {
            TransactionSynchronizationManager.registerSynchronization(new TransactionSynchronization() {
                @Override
                public void afterCommit() {
                    envio.run();
                }
            });
        } else {
            envio.run();
        }
    }
}
