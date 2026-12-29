package com.banca.tecnica.solicitudes.infrastructure.persistence;

import com.banca.tecnica.solicitudes.domain.model.EstadoSolicitud;
import com.banca.tecnica.solicitudes.domain.model.MotivoRechazo;
import org.springframework.data.domain.Page;
import org.springframework.data.domain.Pageable;
import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.data.jpa.repository.Modifying;
import org.springframework.data.jpa.repository.Query;
import org.springframework.data.repository.query.Param;

import java.time.Instant;
import java.util.UUID;

/**
 * Repositorio Spring Data de la tabla {@code solicitud} (§8.3). Solo lo usa
 * {@link SolicitudJpaAdapter}; el resto de la aplicación ve el puerto del dominio.
 */
public interface SolicitudJpaRepository extends JpaRepository<SolicitudEntity, UUID> {

    boolean existsByDocumentoAndCodigoProductoAndEstado(String documento, String codigoProducto, EstadoSolicitud estado);

    Page<SolicitudEntity> findByDocumentoOrderByCreadoEnDesc(String documento, Pageable page);

    /**
     * UPDATE masivo del evento {@code ProductoDesactivado} (§7.3, §8.3): pasa a RECHAZADA con
     * el motivo indicado todas las PENDIENTE del código. El {@code version = version + 1} es
     * obligatorio: sin él, un asesor con la fila cargada en la versión anterior podría aprobar
     * una solicitud que el evento ya rechazó.
     */
    @Modifying(clearAutomatically = true, flushAutomatically = true)
    @Query("update SolicitudEntity s set s.estado = :rechazada, s.motivoRechazo = :motivo, "
            + "s.actualizadoEn = :ahora, s.version = s.version + 1 "
            + "where s.codigoProducto = :codigo and s.estado = :pendiente")
    int rechazarPendientes(@Param("codigo") String codigo, @Param("rechazada") EstadoSolicitud rechazada,
                           @Param("motivo") MotivoRechazo motivo, @Param("ahora") Instant ahora,
                           @Param("pendiente") EstadoSolicitud pendiente);
}
