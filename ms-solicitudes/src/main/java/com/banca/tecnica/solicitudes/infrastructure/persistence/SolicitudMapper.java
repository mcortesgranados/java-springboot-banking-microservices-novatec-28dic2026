package com.banca.tecnica.solicitudes.infrastructure.persistence;

import com.banca.tecnica.solicitudes.domain.model.CodigoProducto;
import com.banca.tecnica.solicitudes.domain.model.DocumentoCliente;
import com.banca.tecnica.solicitudes.domain.model.Monto;
import com.banca.tecnica.solicitudes.domain.model.ProductoConsultado;
import com.banca.tecnica.solicitudes.domain.model.Solicitud;

/**
 * Traduce entre el agregado {@link Solicitud} y la fila {@link SolicitudEntity} (§8.2).
 *
 * <p>La instantánea se guarda en cinco columnas {@code producto_*} y no repite el código del
 * producto: al leer se reconstruye con {@code codigo_producto}. Si la fila no tiene instantánea
 * (motivo {@code PRODUCTO_NO_EXISTE}) el componente llega nulo y el agregado recibe
 * {@code null}. Los objetos de valor se arman aquí, igual que en ms-productos.</p>
 */
public final class SolicitudMapper {

    private SolicitudMapper() {
    }

    public static SolicitudEntity aEntidad(Solicitud solicitud) {
        return new SolicitudEntity(
                solicitud.id(),
                solicitud.documentoCliente().numero(),
                solicitud.codigoProducto().valor(),
                solicitud.montoInicial().importe(),
                solicitud.moneda(),
                solicitud.estado(),
                solicitud.motivoRechazo(),
                aEmbeddable(solicitud.producto()),
                solicitud.creadoEn(),
                solicitud.actualizadoEn(),
                solicitud.version());
    }

    public static Solicitud aDominio(SolicitudEntity entidad) {
        return Solicitud.rehidratar(
                entidad.getId(),
                new DocumentoCliente(entidad.getDocumento()),
                new CodigoProducto(entidad.getCodigoProducto()),
                new Monto(entidad.getMontoInicial()),
                entidad.getMoneda(),
                entidad.getEstado(),
                entidad.getMotivoRechazo(),
                aProducto(entidad.getProducto(), entidad.getCodigoProducto()),
                entidad.getCreadoEn(),
                entidad.getActualizadoEn(),
                entidad.getVersion());
    }

    private static ProductoConsultadoEmbeddable aEmbeddable(ProductoConsultado producto) {
        if (producto == null) {
            return null;
        }
        return new ProductoConsultadoEmbeddable(
                producto.nombre(),
                producto.moneda(),
                producto.montoMinimo(),
                producto.tasaAnual(),
                producto.activo());
    }

    private static ProductoConsultado aProducto(ProductoConsultadoEmbeddable embeddable, String codigoProducto) {
        if (embeddable == null) {
            return null;
        }
        return new ProductoConsultado(
                codigoProducto,
                embeddable.getNombre(),
                embeddable.getMoneda(),
                embeddable.getMontoMinimo(),
                embeddable.getTasaAnual(),
                Boolean.TRUE.equals(embeddable.getActivo()));
    }
}
