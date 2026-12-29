package com.banca.tecnica.solicitudes.infrastructure.web;

import com.banca.tecnica.solicitudes.domain.exception.DatosInvalidosException;
import com.banca.tecnica.solicitudes.domain.model.DocumentoCliente;
import com.banca.tecnica.solicitudes.domain.model.Solicitud;
import com.banca.tecnica.solicitudes.domain.port.in.GestionSolicitudesUseCase;
import com.banca.tecnica.solicitudes.infrastructure.web.dto.CrearSolicitudRequest;
import com.banca.tecnica.solicitudes.infrastructure.web.dto.PaginaRespuesta;
import com.banca.tecnica.solicitudes.infrastructure.web.dto.SolicitudResponse;
import io.swagger.v3.oas.annotations.Operation;
import io.swagger.v3.oas.annotations.responses.ApiResponse;
import io.swagger.v3.oas.annotations.tags.Tag;
import jakarta.validation.Valid;
import org.springframework.data.domain.Page;
import org.springframework.data.domain.PageRequest;
import org.springframework.data.domain.Pageable;
import org.springframework.http.ResponseEntity;
import org.springframework.security.access.prepost.PreAuthorize;
import org.springframework.security.core.Authentication;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RestController;

import java.net.URI;
import java.util.UUID;

/**
 * Adaptador de entrada REST de las solicitudes (§5.6 a §5.9, diagrama de clases 4). El
 * controlador solo traduce: delega en {@link GestionSolicitudesUseCase} y declara el rol con
 * {@code @PreAuthorize}; el gateway repite la misma matriz.
 */
@RestController
@RequestMapping("/api/solicitudes")
@Tag(name = "Solicitudes", description = "Solicitudes de apertura de productos")
public class SolicitudController {

    private static final int TAMANO_MIN = 1;
    private static final int TAMANO_MAX = 100;

    private final GestionSolicitudesUseCase casoUso;

    public SolicitudController(GestionSolicitudesUseCase casoUso) {
        this.casoUso = casoUso;
    }

    /**
     * §5.6: alta de solicitud. 201 con Location y el SolicitudResponse en el estado resultante,
     * PENDIENTE o RECHAZADA con su motivo (los dos desenlaces de SOL-01 son 201).
     */
    @PostMapping
    @PreAuthorize("hasRole('CLIENTE')")
    @Operation(summary = "Crea una solicitud de apertura",
            description = "SOL-01. Nace PENDIENTE o RECHAZADA con motivo; en ambos casos 201.")
    @ApiResponse(responseCode = "201", description = "Solicitud creada; cabecera Location con su ruta")
    @ApiResponse(responseCode = "400", description = "DATOS_INVALIDOS")
    @ApiResponse(responseCode = "409", description = "SOLICITUD_PENDIENTE_DUPLICADA")
    @ApiResponse(responseCode = "503", description = "CATALOGO_NO_DISPONIBLE")
    public ResponseEntity<SolicitudResponse> crear(@Valid @RequestBody CrearSolicitudRequest request) {
        Solicitud creada = casoUso.crear(SolicitudWebMapper.aCmd(request));
        URI location = URI.create("/api/solicitudes/" + creada.id());
        return ResponseEntity.created(location).body(SolicitudWebMapper.aResponse(creada));
    }

    /**
     * §5.7: aprobación de una solicitud PENDIENTE. 200 con el estado resultante (APROBADA, o
     * RECHAZADA si la revalidación da un motivo); el asesor es el {@code sub} del token.
     */
    @PostMapping("/{id}/aprobacion")
    @PreAuthorize("hasRole('ASESOR')")
    @Operation(summary = "Aprueba una solicitud pendiente",
            description = "SOL-02. Revalida el catálogo; 200 con APROBADA o RECHAZADA según el resultado.")
    @ApiResponse(responseCode = "200", description = "Solicitud aprobada o rechazada en la revalidación")
    @ApiResponse(responseCode = "404", description = "SOLICITUD_NO_ENCONTRADA")
    @ApiResponse(responseCode = "409", description = "SOLICITUD_NO_PENDIENTE o VERSION_DESACTUALIZADA")
    @ApiResponse(responseCode = "503", description = "CATALOGO_NO_DISPONIBLE")
    public SolicitudResponse aprobar(@PathVariable UUID id, Authentication autenticacion) {
        return SolicitudWebMapper.aResponse(casoUso.aprobar(id, autenticacion.getName()));
    }

    /** §5.8: consulta puntual. ASESOR y CLIENTE; un CLIENTE solo las suyas (403 SIN_PERMISO). */
    @GetMapping("/{id}")
    @PreAuthorize("hasAnyRole('ASESOR', 'CLIENTE')")
    @Operation(summary = "Consulta una solicitud por id",
            description = "Un ASESOR ve cualquiera; un CLIENTE solo las de su documento.")
    @ApiResponse(responseCode = "200", description = "Solicitud encontrada")
    @ApiResponse(responseCode = "403", description = "SIN_PERMISO")
    @ApiResponse(responseCode = "404", description = "SOLICITUD_NO_ENCONTRADA")
    public SolicitudResponse consultar(@PathVariable UUID id) {
        return SolicitudWebMapper.aResponse(casoUso.consultar(id));
    }

    /**
     * §5.9: listado por documento, paginado y ordenado por fecha de creación descendente. El
     * ASESOR consulta cualquier documento; el CLIENTE solo el suyo (403 SIN_PERMISO).
     */
    @GetMapping
    @PreAuthorize("hasAnyRole('ASESOR', 'CLIENTE')")
    @Operation(summary = "Lista las solicitudes de un cliente",
            description = "Documento obligatorio; orden por creadoEn descendente.")
    @ApiResponse(responseCode = "200", description = "Página de solicitudes")
    @ApiResponse(responseCode = "400", description = "DATOS_INVALIDOS")
    @ApiResponse(responseCode = "403", description = "SIN_PERMISO")
    public PaginaRespuesta<SolicitudResponse> listar(
            @RequestParam String documento,
            @RequestParam(defaultValue = "0") int page,
            @RequestParam(defaultValue = "20") int size) {
        if (page < 0) {
            throw new DatosInvalidosException("page debe ser mayor o igual que 0.");
        }
        if (size < TAMANO_MIN || size > TAMANO_MAX) {
            throw new DatosInvalidosException("size debe estar entre 1 y 100.");
        }
        Pageable pagina = PageRequest.of(page, size);
        Page<Solicitud> resultado = casoUso.listarPorCliente(new DocumentoCliente(documento), pagina);
        return SolicitudWebMapper.aPagina(resultado);
    }
}
