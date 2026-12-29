package com.banca.tecnica.solicitudes.infrastructure.persistence;

import com.banca.tecnica.solicitudes.domain.exception.SolicitudPendienteDuplicadaException;
import com.banca.tecnica.solicitudes.domain.model.CodigoProducto;
import com.banca.tecnica.solicitudes.domain.model.DocumentoCliente;
import com.banca.tecnica.solicitudes.domain.model.EstadoSolicitud;
import com.banca.tecnica.solicitudes.domain.model.MotivoRechazo;
import com.banca.tecnica.solicitudes.domain.model.Solicitud;
import com.banca.tecnica.solicitudes.domain.port.out.SolicitudRepository;
import org.springframework.dao.DataIntegrityViolationException;
import org.springframework.data.domain.Page;
import org.springframework.data.domain.PageRequest;
import org.springframework.data.domain.Pageable;
import org.springframework.stereotype.Repository;
import org.springframework.transaction.annotation.Transactional;

import java.time.Instant;
import java.util.Optional;
import java.util.UUID;

/**
 * Adaptador de salida JPA del puerto {@link SolicitudRepository} (§4.2, §8.3).
 *
 * <p>{@code guardar} hace {@code saveAndFlush} para que la versión vuelva al agregado en la
 * misma transacción, y traduce la violación del índice único parcial
 * {@code ux_solicitud_pendiente} a {@link SolicitudPendienteDuplicadaException}
 * (409 SOLICITUD_PENDIENTE_DUPLICADA): es la última defensa de RN-05 si dos altas del mismo
 * cliente y producto pasan a la vez la comprobación previa.</p>
 *
 * <p>{@code rechazarPendientes} delega en el UPDATE masivo y le fija los valores del evento:
 * estado RECHAZADA, motivo {@code PRODUCTO_DESACTIVADO} (UC-11) y la hora del servidor.</p>
 */
@Repository
public class SolicitudJpaAdapter implements SolicitudRepository {

    private static final String UX_PENDIENTE = "ux_solicitud_pendiente";

    private final SolicitudJpaRepository jpaRepository;

    public SolicitudJpaAdapter(SolicitudJpaRepository jpaRepository) {
        this.jpaRepository = jpaRepository;
    }

    @Override
    public Solicitud guardar(Solicitud solicitud) {
        try {
            SolicitudEntity guardada = jpaRepository.saveAndFlush(SolicitudMapper.aEntidad(solicitud));
            return SolicitudMapper.aDominio(guardada);
        } catch (DataIntegrityViolationException ex) {
            if (menciona(ex, UX_PENDIENTE)) {
                throw new SolicitudPendienteDuplicadaException();
            }
            throw ex;
        }
    }

    @Override
    public Optional<Solicitud> buscarPorId(UUID id) {
        return jpaRepository.findById(id).map(SolicitudMapper::aDominio);
    }

    @Override
    public boolean existePendiente(DocumentoCliente documento, CodigoProducto codigo) {
        return jpaRepository.existsByDocumentoAndCodigoProductoAndEstado(
                documento.numero(), codigo.valor(), EstadoSolicitud.PENDIENTE);
    }

    @Override
    public Page<Solicitud> listarPorCliente(DocumentoCliente documento, Pageable page) {
        Pageable orden = page.isUnpaged() || !page.getSort().isSorted()
                ? page
                : PageRequest.of(page.getPageNumber(), page.getPageSize());
        return jpaRepository.findByDocumentoOrderByCreadoEnDesc(documento.numero(), orden)
                .map(SolicitudMapper::aDominio);
    }

    /**
     * {@code @Transactional} con propagación REQUIRED: si lo llama el consumidor del evento
     * (que ya abrió transacción) se une a ella, y así el INSERT en {@code evento_procesado} y
     * este UPDATE se confirman juntos; si se llama suelto, abre su propia transacción porque
     * un UPDATE masivo de Spring Data necesita una.
     */
    @Override
    @Transactional
    public int rechazarPendientes(String codigo) {
        return jpaRepository.rechazarPendientes(
                codigo, EstadoSolicitud.RECHAZADA, MotivoRechazo.PRODUCTO_DESACTIVADO, Instant.now(),
                EstadoSolicitud.PENDIENTE);
    }

    private static boolean menciona(Throwable error, String texto) {
        for (Throwable actual = error; actual != null; actual = actual.getCause()) {
            if (actual.getMessage() != null && actual.getMessage().contains(texto)) {
                return true;
            }
        }
        return false;
    }
}
