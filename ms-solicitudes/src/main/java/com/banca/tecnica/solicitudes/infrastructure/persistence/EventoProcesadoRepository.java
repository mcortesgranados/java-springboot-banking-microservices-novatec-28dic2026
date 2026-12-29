package com.banca.tecnica.solicitudes.infrastructure.persistence;

import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.data.jpa.repository.Modifying;
import org.springframework.data.jpa.repository.Query;
import org.springframework.data.repository.query.Param;

import java.time.Instant;
import java.util.UUID;

/**
 * Repositorio Spring Data de la tabla {@code evento_procesado} (§8.3).
 *
 * <p>La idempotencia del consumo (PA-04) es un {@code INSERT ... ON CONFLICT (evento_id) DO
 * NOTHING}: devuelve 1 si el evento era nuevo y 0 si ya estaba. No se captura la excepción de
 * clave primaria porque en PostgreSQL un INSERT fallido aborta la transacción en curso y el
 * UPDATE de las pendientes ya no podría ejecutarse; con ON CONFLICT la transacción sigue viva
 * y es la base la que decide, sin ventana de carrera.</p>
 */
public interface EventoProcesadoRepository extends JpaRepository<EventoProcesado, UUID> {

    @Modifying
    @Query(value = "insert into evento_procesado (evento_id, producto_id, procesado_en) "
            + "values (:eventoId, :productoId, :procesadoEn) on conflict (evento_id) do nothing",
            nativeQuery = true)
    int insertarSiNoExiste(@Param("eventoId") UUID eventoId, @Param("productoId") UUID productoId,
                           @Param("procesadoEn") Instant procesadoEn);
}
