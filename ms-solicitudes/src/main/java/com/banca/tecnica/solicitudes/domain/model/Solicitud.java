package com.banca.tecnica.solicitudes.domain.model;

import com.banca.tecnica.solicitudes.domain.exception.DatosInvalidosException;
import com.banca.tecnica.solicitudes.domain.exception.SolicitudNoPendienteException;

import java.time.Instant;
import java.util.UUID;

/**
 * Agregado raíz de las solicitudes de apertura (§4.2, §11.1; SOL-01, SOL-02).
 *
 * <p>Nace PENDIENTE y sin motivo; guarda la instantánea {@link ProductoConsultado} que
 * devolvió el catálogo (puede ser {@code null} si el producto no existe). De PENDIENTE
 * solo se sale a APROBADA o RECHAZADA, y una solicitud cerrada no admite más
 * transiciones. El agregado no conoce Spring ni JPA.</p>
 */
public class Solicitud {

    private final UUID id;
    private final DocumentoCliente documentoCliente;
    private final CodigoProducto codigoProducto;
    private final Monto montoInicial;
    private final Moneda moneda;
    private EstadoSolicitud estado;
    private MotivoRechazo motivoRechazo;
    private ProductoConsultado producto;
    private final Instant creadoEn;
    private Instant actualizadoEn;
    private final long version;

    private Solicitud(UUID id, DocumentoCliente documentoCliente, CodigoProducto codigoProducto, Monto montoInicial,
                      Moneda moneda, EstadoSolicitud estado, MotivoRechazo motivoRechazo,
                      ProductoConsultado producto, Instant creadoEn, Instant actualizadoEn, long version) {
        this.id = id;
        this.documentoCliente = documentoCliente;
        this.codigoProducto = codigoProducto;
        this.montoInicial = montoInicial;
        this.moneda = moneda;
        this.estado = estado;
        this.motivoRechazo = motivoRechazo;
        this.producto = producto;
        this.creadoEn = creadoEn;
        this.actualizadoEn = actualizadoEn;
        this.version = version;
    }

    /**
     * Fábrica estática del alta (§4.2, §7.1). Valida el documento ({@code validarDocumento()})
     * y construye los objetos de valor; asigna id y fechas, nace PENDIENTE sin motivo y con
     * version 0, y guarda la instantánea (que puede ser null si el catálogo respondió 404).
     */
    public static Solicitud crear(CrearSolicitudCmd datos, ProductoConsultado producto) {
        if (datos == null) {
            throw new DatosInvalidosException("Los datos de la solicitud son obligatorios.");
        }
        DocumentoCliente documento = validarDocumento(datos.documento());
        CodigoProducto codigo = new CodigoProducto(datos.codigoProducto());
        Monto monto = new Monto(datos.montoInicial());
        Moneda moneda = datos.moneda();
        if (moneda == null) {
            throw new DatosInvalidosException("La moneda es obligatoria.");
        }
        Instant ahora = Instant.now();
        return new Solicitud(UUID.randomUUID(), documento, codigo, monto, moneda, EstadoSolicitud.PENDIENTE, null,
                producto, ahora, ahora, 0L);
    }

    /**
     * Reconstruye el agregado desde persistencia (decisión: la usa el mapper de JPA en F6).
     * No aplica reglas de negocio: los datos ya pasaron por {@link #crear}, {@link #aprobar}
     * o {@link #rechazar}.
     */
    public static Solicitud rehidratar(UUID id, DocumentoCliente documentoCliente, CodigoProducto codigoProducto,
                                       Monto montoInicial, Moneda moneda, EstadoSolicitud estado,
                                       MotivoRechazo motivoRechazo, ProductoConsultado producto,
                                       Instant creadoEn, Instant actualizadoEn, long version) {
        return new Solicitud(id, documentoCliente, codigoProducto, montoInicial, moneda, estado, motivoRechazo,
                producto, creadoEn, actualizadoEn, version);
    }

    /**
     * PENDIENTE → APROBADA (§4.2, §7.2). Falla con 409 {@code SOLICITUD_NO_PENDIENTE} si ya
     * está cerrada. El {@code asesor} (claim {@code sub} del token) se usa para la línea de
     * log del servicio; el agregado no lo persiste.
     */
    public void aprobar(String asesor) {
        exigirEstadoPendiente();
        this.estado = EstadoSolicitud.APROBADA;
        this.actualizadoEn = Instant.now();
    }

    /**
     * PENDIENTE → RECHAZADA con motivo (§4.2, §7.1 y §7.2). Falla con 409
     * {@code SOLICITUD_NO_PENDIENTE} si ya está cerrada y con 400 si el motivo es nulo.
     */
    public void rechazar(MotivoRechazo motivo) {
        exigirEstadoPendiente();
        if (motivo == null) {
            throw new DatosInvalidosException("El motivo de rechazo es obligatorio.");
        }
        this.estado = EstadoSolicitud.RECHAZADA;
        this.motivoRechazo = motivo;
        this.actualizadoEn = Instant.now();
    }

    public boolean estaPendiente() {
        return estado == EstadoSolicitud.PENDIENTE;
    }

    /** true si la solicitud es del producto indicado. */
    public boolean esDelProducto(CodigoProducto codigo) {
        return codigoProducto.equals(codigo);
    }

    /**
     * Reemplaza la instantánea con lo que respondió el catálogo al revalidar (§4.2, §7.2);
     * admite null cuando el producto ya no existe.
     */
    public void actualizarInstantanea(ProductoConsultado producto) {
        this.producto = producto;
    }

    /**
     * Comprueba que la solicitud siga PENDIENTE y si no lanza 409
     * {@code SOLICITUD_NO_PENDIENTE}. La llama el servicio como primera comprobación de
     * {@code aprobar()} (secuencia 3, paso 5) para no gastar una llamada al catálogo con una
     * solicitud ya cerrada; también la usan {@link #aprobar(String)} y
     * {@link #rechazar(MotivoRechazo)}.
     */
    public void exigirEstadoPendiente() {
        if (!estaPendiente()) {
            throw new SolicitudNoPendienteException();
        }
    }

    private static DocumentoCliente validarDocumento(String documento) {
        return new DocumentoCliente(documento);
    }

    public UUID id() {
        return id;
    }

    public DocumentoCliente documentoCliente() {
        return documentoCliente;
    }

    public CodigoProducto codigoProducto() {
        return codigoProducto;
    }

    public Monto montoInicial() {
        return montoInicial;
    }

    public Moneda moneda() {
        return moneda;
    }

    public EstadoSolicitud estado() {
        return estado;
    }

    public MotivoRechazo motivoRechazo() {
        return motivoRechazo;
    }

    public ProductoConsultado producto() {
        return producto;
    }

    public Instant creadoEn() {
        return creadoEn;
    }

    public Instant actualizadoEn() {
        return actualizadoEn;
    }

    public long version() {
        return version;
    }
}
