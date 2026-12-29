package com.banca.tecnica.productos.infrastructure.messaging;

import org.springframework.beans.factory.annotation.Value;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;
import org.springframework.kafka.config.TopicBuilder;

import org.apache.kafka.clients.admin.NewTopic;

/**
 * Topic {@code productos.eventos} (§9): lo crea ms-productos al arrancar con un bean
 * {@code NewTopic} que aplica {@code KafkaAdmin}; el broker arranca con
 * {@code auto.create.topics.enable=false}, así que esta es la única vía. Una partición y
 * una réplica, como en el compose de un solo nodo.
 */
@Configuration
public class KafkaTopicoConfig {

    @Bean
    public NewTopic productosEventos(@Value("${productos.eventos.topic}") String topic) {
        return TopicBuilder.name(topic).partitions(1).replicas(1).build();
    }
}
