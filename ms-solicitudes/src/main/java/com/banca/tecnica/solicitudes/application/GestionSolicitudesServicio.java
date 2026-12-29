package com.banca.tecnica.solicitudes.application;

import com.banca.tecnica.solicitudes.domain.exception.DatosInvalidosException;
import com.banca.tecnica.solicitudes.domain.exception.SolicitudNoEncontradaException;
import com.banca.tecnica.solicitudes.domain.exception.SolicitudPendienteDuplicadaException;
import com.banca.tecnica.solicitudes.domain.model.CodigoProducto;
import com.banca.tecnica.solicitudes.domain.model.CrearSolicitudCmd;
import com.banca.tecnica.solicitudes.domain.model.DocumentoCliente;
import com.banca.tecnica.solicitudes.domain.model.Monto;
import com.banca.tecnica.solicitudes.domain.model.MotivoRechazo;
import com.banca.tecnica.solicitudes.domain.model.ProductoConsultado;
import com.banca.tecnica.solicitudes.domain.model.Solicitud;
import com.banca.tecnica.solicitudes.domain.model.ValidadorSolicitud;
import com.banca.tecnica.solicitudes.domain.port.in.GestionSolicitudesUseCase;
import com.banca.tecnica.solicitudes.domain.port.out.ProductoCatalogoPort;
import com.banca.tecnica.solicitudes.domain.port.out.SolicitudRepository;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.data.domain.Page;
import org.springframework.data.domain.Pageable;
import org.springframework.security.access.AccessDeniedException;
import org.springframework.security.core.Authentication;
import org.springframework.security.core.context.SecurityContextHolder;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.util.Optional;
import java.util.UUID;

/**
 * Servicio de aplicación de las solicitudes (§4.2, §7.1 y §7.2): orquesta el agregado
 * {@link Solicitud}, el repositorio, el catálogo y el validador. Depende solo de los puertos
 * del dominio (PA-01).
 *
 * <p>Escrituras con {@code @Transactional} y consultas con {@code readOnly = true}. El orden
 * de {@link #crear} es contrato: RN-05 se comprueba antes de llamar al catálogo, un fallo del
 * catálogo no guarda nada y un rechazo por reglas sí se guarda (201).</p>
 *
 * <p>«Un cliente solo ve las suyas» (UC-10, §5.8 y §5.9): {@link #consultar} y
 * {@link #listarPorCliente} leen la autenticación del contexto de seguridad y, si solo tiene
 * el rol CLIENTE, exigen que el documento sea el {@code sub} del token; si no, lanzan
 * {@code AccessDeniedException}, que la cadena de seguridad convierte en 403 SIN_PERMISO.</p>
 */
@Service
public class GestionSolicitudesServicio implements GestionSolicitudesUseCase {

    private static final Logger log = LoggerFactory.getLogger(GestionSolicitudesServicio.class);
    private static final String ROLE_CLIENTE = "ROLE_CLIENTE";
    private static final String ROLE_ASESOR = "ROLE_ASESOR";
    private static final String ROLE_ADMINISTRADOR = "ROLE_ADMINISTRADOR";
    private static final String MENSAJE_SOLO_LAS_SUYAS = "Un cliente solo puede consultar sus propias solicitudes.";

    private final SolicitudRepository repositorio;
    private final ProductoCatalogoPort catalogo;
    private final ValidadorSolicitud validador;

    public GestionSolicitudesServicio(SolicitudRepository repositorio, ProductoCatalogoPort catalogo,
                                      ValidadorSolicitud validador) {
        this.repositorio = repositorio;
        this.catalogo = catalogo;
        this.validador = validador;
    }

    /**
     * Alta de una solicitud (SOL-01, §7.1). Valida documento, monto y código; si ya hay una
     * PENDIENTE del mismo cliente y producto lanza 409 sin llamar al catálogo (RN-05); consulta
     * el catálogo (un fallo lanza 503 y no se guarda nada); pasa el validador y guarda la
     * solicitud PENDIENTE o RECHAZADA con su motivo. En los dos desenlaces devuelve la
     * solicitud guardada: el controlador responde 201.
     */
    @Override
    @Transactional
    public Solicitud crear(CrearSolicitudCmd cmd) {
        if (cmd == null) {
            throw new DatosInvalidosException("Los datos de la solicitud son obligatorios.");
        }
        DocumentoCliente documento = new DocumentoCliente(cmd.documento());
        Monto monto = new Monto(cmd.montoInicial());
        CodigoProducto codigo = new CodigoProducto(cmd.codigoProducto());
        if (cmd.moneda() == null) {
            throw new DatosInvalidosException("La moneda es obligatoria.");
        }
        if (repositorio.existePendiente(documento, codigo)) {
            throw new SolicitudPendienteDuplicadaException();
        }
        ProductoConsultado producto = catalogo.obtenerProducto(codigo.valor());
        Optional<MotivoRechazo> motivo = validador.validar(producto, monto, cmd.moneda());
        Solicitud solicitud = Solicitud.crear(cmd, producto);
        motivo.ifPresent(solicitud::rechazar);
        return repositorio.guardar(solicitud);
    }

    /**
     * Aprobación de una solicitud PENDIENTE (SOL-02, §7.2). 404 si no existe; 409
     * SOLICITUD_NO_PENDIENTE si ya está cerrada (sin llamar al catálogo); revalida contra el
     * catálogo actual (503 sin tocar nada), refresca la instantánea con lo que respondió y, si
     * el validador da un motivo, la solicitud queda RECHAZADA con ese motivo en lugar de
     * APROBADA. El asesor solo va al log. La respuesta es 200 con el estado resultante.
     */
    @Override
    @Transactional
    public Solicitud aprobar(UUID id, String asesor) {
        Solicitud solicitud = repositorio.buscarPorId(id)
                .orElseThrow(() -> new SolicitudNoEncontradaException(id));
        solicitud.exigirEstadoPendiente();
        String codigo = solicitud.codigoProducto().valor();
        ProductoConsultado producto = catalogo.obtenerProducto(codigo);
        Optional<MotivoRechazo> motivo = validador.validar(producto, solicitud.montoInicial(), solicitud.moneda());
        solicitud.actualizarInstantanea(producto);
        if (motivo.isPresent()) {
            solicitud.rechazar(motivo.get());
            log.info("Solicitud {} rechazada al revalidar el producto {}: {} (asesor {})",
                    id, codigo, motivo.get(), asesor);
        } else {
            solicitud.aprobar(asesor);
            log.info("Solicitud {} aprobada por {} para el producto {}", id, asesor, codigo);
        }
        return repositorio.guardar(solicitud);
    }

    /** Consulta puntual (§5.8): 404 si no existe y 403 SIN_PERMISO si un CLIENTE pide una ajena. */
    @Override
    @Transactional(readOnly = true)
    public Solicitud consultar(UUID id) {
        Solicitud solicitud = repositorio.buscarPorId(id)
                .orElseThrow(() -> new SolicitudNoEncontradaException(id));
        exigirPuedeVer(solicitud.documentoCliente());
        return solicitud;
    }

    /**
     * Listado por documento (§5.9), ordenado por fecha de creación descendente por el
     * repositorio. El ASESOR consulta cualquier documento; el CLIENTE solo el suyo.
     */
    @Override
    @Transactional(readOnly = true)
    public Page<Solicitud> listarPorCliente(DocumentoCliente documento, Pageable pagina) {
        if (documento == null) {
            throw new DatosInvalidosException("El documento es obligatorio.");
        }
        if (pagina == null) {
            throw new DatosInvalidosException("La paginación es obligatoria.");
        }
        exigirPuedeVer(documento);
        return repositorio.listarPorCliente(documento, pagina);
    }

    /**
     * Aplica el evento {@code ProductoDesactivado} (§7.3, COM-02): delega en el UPDATE masivo
     * del repositorio, que pasa a RECHAZADA con motivo {@code PRODUCTO_DESACTIVADO}, fecha de
     * actualización nueva y {@code version} incrementada todas las PENDIENTE del código.
     *
     * <p>{@code @Transactional} con propagación REQUIRED: la llama el listener del evento, que
     * ya abrió transacción, y se une a ella para que el INSERT en {@code evento_procesado} y
     * este UPDATE se confirmen juntos o no se confirme ninguno. Llamada suelta abre su propia
     * transacción.</p>
     *
     * @return filas PENDIENTE que pasaron a RECHAZADA (para el log)
     */
    @Override
    @Transactional
    public int rechazarPendientes(String codigo, UUID eventoId) {
        if (codigo == null || codigo.isBlank()) {
            log.warn("Evento {} sin código de producto: no hay solicitudes que rechazar", eventoId);
            return 0;
        }
        int afectadas = repositorio.rechazarPendientes(codigo);
        log.info("Evento {}: producto {} desactivado, {} solicitudes PENDIENTE pasan a RECHAZADA con motivo {}",
                eventoId, codigo, afectadas, MotivoRechazo.PRODUCTO_DESACTIVADO);
        return afectadas;
    }

    /**
     * UC-10: un token que solo tiene ROLE_CLIENTE ve únicamente las solicitudes cuyo
     * documento es su {@code sub}. Un ASESOR (o un ADMINISTRADOR) ve cualquiera. Sin
     * autenticación en el contexto (pruebas unitarias, llamadas internas) no restringe: la
     * cadena de seguridad ya exige token antes de llegar aquí.
     */
    private static void exigirPuedeVer(DocumentoCliente documento) {
        Authentication autenticacion = SecurityContextHolder.getContext().getAuthentication();
        if (autenticacion == null) {
            return;
        }
        boolean esCliente = tieneRol(autenticacion, ROLE_CLIENTE);
        boolean esPrivilegiado = tieneRol(autenticacion, ROLE_ASESOR) || tieneRol(autenticacion, ROLE_ADMINISTRADOR);
        if (esCliente && !esPrivilegiado && !documento.numero().equals(autenticacion.getName())) {
            throw new AccessDeniedException(MENSAJE_SOLO_LAS_SUYAS);
        }
    }

    private static boolean tieneRol(Authentication autenticacion, String rol) {
        return autenticacion.getAuthorities().stream().anyMatch(a -> rol.equals(a.getAuthority()));
    }
}
