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

    /**
     * Efecto del evento {@code ProductoDesactivado} (§7.3, COM-02): pasa a RECHAZADA con
     * motivo {@code PRODUCTO_DESACTIVADO} todas las solicitudes PENDIENTE del código indicado,
     * en un UPDATE masivo que incrementa {@code version}. Las APROBADA y RECHAZADA no se
     * tocan y las PENDIENTE de otros códigos tampoco. Recibe el código como cadena porque
     * llega del evento de otro servicio; un código sin solicitudes afecta cero filas.
     *
     * @param codigo   código del producto que se desactivó
     * @param eventoId identificador del evento que provocó el cambio (para el log)
     * @return número de filas PENDIENTE que pasaron a RECHAZADA
     */
    int rechazarPendientes(String codigo, UUID eventoId);
}
