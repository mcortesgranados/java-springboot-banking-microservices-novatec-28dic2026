package com.banca.tecnica.solicitudes.domain.port.out;

import com.banca.tecnica.solicitudes.domain.model.CodigoProducto;
import com.banca.tecnica.solicitudes.domain.model.DocumentoCliente;
import com.banca.tecnica.solicitudes.domain.model.Solicitud;
import org.springframework.data.domain.Page;
import org.springframework.data.domain.Pageable;

import java.util.Optional;
import java.util.UUID;

/**
 * Puerto de salida de persistencia de solicitudes (§4.2, §8.3). Lo implementa
 * {@code SolicitudJpaAdapter} en F6; el dominio y la aplicación no conocen JPA.
 *
 * <p>{@code rechazarPendientes} es el UPDATE masivo de §8.3: todas las PENDIENTE del código
 * pasan a RECHAZADA con motivo {@code PRODUCTO_DESACTIVADO} y con {@code version} incrementada.
 * Recibe el código como cadena porque llega del evento {@code ProductoDesactivado} de otro
 * servicio: un código que no exista en la base afecta cero filas y no es un error.</p>
 */
public interface SolicitudRepository {

    Solicitud guardar(Solicitud solicitud);

    Optional<Solicitud> buscarPorId(UUID id);

    boolean existePendiente(DocumentoCliente documento, CodigoProducto codigo);

    Page<Solicitud> listarPorCliente(DocumentoCliente documento, Pageable page);

    /** Devuelve el número de filas PENDIENTE que pasaron a RECHAZADA. */
    int rechazarPendientes(String codigo);
}
