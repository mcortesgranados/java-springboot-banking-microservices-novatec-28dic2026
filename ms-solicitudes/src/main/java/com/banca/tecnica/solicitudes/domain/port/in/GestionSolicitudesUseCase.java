package com.banca.tecnica.solicitudes.domain.port.in;

import com.banca.tecnica.solicitudes.domain.model.CrearSolicitudCmd;
import com.banca.tecnica.solicitudes.domain.model.DocumentoCliente;
import com.banca.tecnica.solicitudes.domain.model.Solicitud;
import org.springframework.data.domain.Page;
import org.springframework.data.domain.Pageable;

import java.util.UUID;

/**
 * Puerto de entrada de las solicitudes (diagrama de clases 4; §4.2). Lo implementa
 * {@code GestionSolicitudesServicio} en F8 y lo consumen {@code SolicitudController} y, en
 * F9, el consumidor del evento (que añade {@code rechazarPendientes}).
 *
 * <p>Nota: {@code Page} y {@code Pageable} son de Spring Data porque así están publicadas
 * las firmas en el diagrama y en §4.2; el modelo (domain.model) no importa Spring.</p>
 */
public interface GestionSolicitudesUseCase {

    Solicitud crear(CrearSolicitudCmd cmd);

    Solicitud aprobar(UUID id, String asesor);

    Solicitud consultar(UUID id);

    Page<Solicitud> listarPorCliente(DocumentoCliente documento, Pageable pagina);
}
