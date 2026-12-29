package com.banca.tecnica.productos.domain.port.out;

/**
 * Puerto de salida del aviso de desactivación (COM-02). Lo implementa KafkaEventoPublisher
 * en F4 y, en las pruebas, un doble.
 */
public interface ProductoEventoPublisher {

    void publicar(Evento evento);
}
