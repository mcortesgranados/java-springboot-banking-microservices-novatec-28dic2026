package com.banca.tecnica.productos.infrastructure.messaging;

import com.banca.tecnica.productos.domain.port.out.Evento;
import com.fasterxml.jackson.databind.ObjectMapper;
import com.fasterxml.jackson.databind.SerializationFeature;
import com.fasterxml.jackson.datatype.jsr310.JavaTimeModule;
import org.springframework.kafka.support.serializer.JsonSerializer;

/**
 * Serializador JSON de {@link Evento} (§9, COM-02). Escribe {@code ocurridoEn} como texto
 * ISO-8601 ("2026-12-16T15:04:05Z"), la forma que fija el contrato del evento; el
 * {@code JsonSerializer} por defecto de Spring Kafka, con su propio {@code ObjectMapper},
 * lo escribiría como número epoch.
 *
 * <p>Spring Boot lo instancia por nombre desde {@code spring.kafka.producer.value-serializer},
 * por eso necesita el constructor sin argumentos. El resto de la configuración del productor
 * (acks, idempotencia y {@code spring.json.add.type.headers: false}) sigue en el YAML.</p>
 */
public class EventoJsonSerializer extends JsonSerializer<Evento> {

    public EventoJsonSerializer() {
        super(new ObjectMapper()
                .registerModule(new JavaTimeModule())
                .disable(SerializationFeature.WRITE_DATES_AS_TIMESTAMPS));
    }
}
