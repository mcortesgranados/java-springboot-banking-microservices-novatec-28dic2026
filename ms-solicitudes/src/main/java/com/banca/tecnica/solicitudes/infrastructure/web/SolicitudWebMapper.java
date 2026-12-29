package com.banca.tecnica.solicitudes.infrastructure.web;

import com.banca.tecnica.solicitudes.domain.model.CrearSolicitudCmd;
import com.banca.tecnica.solicitudes.domain.model.Solicitud;
import com.banca.tecnica.solicitudes.infrastructure.web.dto.CrearSolicitudRequest;
import com.banca.tecnica.solicitudes.infrastructure.web.dto.PaginaRespuesta;
import com.banca.tecnica.solicitudes.infrastructure.web.dto.SolicitudResponse;
import org.springframework.data.domain.Page;

/**
 * Conversión entre el contrato HTTP y el dominio (§3.5): peticiones a comandos y agregados a
 * respuestas. No tiene lógica de negocio; los comandos los valida el dominio.
 */
public final class SolicitudWebMapper {

    private SolicitudWebMapper() {
    }

    public static CrearSolicitudCmd aCmd(CrearSolicitudRequest request) {
        return new CrearSolicitudCmd(
                request.documento(),
                request.codigoProducto(),
                request.montoInicial(),
                request.moneda());
    }

    public static SolicitudResponse aResponse(Solicitud solicitud) {
        return SolicitudResponse.desde(solicitud);
    }

    public static PaginaRespuesta<SolicitudResponse> aPagina(Page<Solicitud> pagina) {
        return PaginaRespuesta.desde(pagina, SolicitudWebMapper::aResponse);
    }
}
