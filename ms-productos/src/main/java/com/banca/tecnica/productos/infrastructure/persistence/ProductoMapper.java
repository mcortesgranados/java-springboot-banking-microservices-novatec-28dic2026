package com.banca.tecnica.productos.infrastructure.persistence;

import com.banca.tecnica.productos.domain.model.CodigoProducto;
import com.banca.tecnica.productos.domain.model.Monto;
import com.banca.tecnica.productos.domain.model.Producto;
import com.banca.tecnica.productos.domain.model.TasaInteres;

/**
 * Traduce entre el agregado {@link Producto} y la fila {@link ProductoEntity} (§8.2).
 * Es el único sitio donde se construyen {@link CodigoProducto}, {@link TasaInteres} y
 * {@link Monto} desde la fila, y donde se leen sus valores para la entidad.
 */
public final class ProductoMapper {

    private ProductoMapper() {
    }

    public static ProductoEntity aEntidad(Producto producto) {
        return new ProductoEntity(
                producto.id(),
                producto.codigo().valor(),
                producto.nombre(),
                producto.tipo(),
                producto.descripcion(),
                producto.tasaAnual().valor(),
                producto.montoMinimo().importe(),
                producto.moneda(),
                producto.estado(),
                producto.creadoEn(),
                producto.actualizadoEn(),
                producto.version());
    }

    public static Producto aDominio(ProductoEntity entidad) {
        return Producto.rehidratar(
                entidad.getId(),
                new CodigoProducto(entidad.getCodigo()),
                entidad.getNombre(),
                entidad.getTipo(),
                entidad.getDescripcion(),
                new TasaInteres(entidad.getTasaAnual()),
                new Monto(entidad.getMontoMinimo()),
                entidad.getMoneda(),
                entidad.getEstado(),
                entidad.getCreadoEn(),
                entidad.getActualizadoEn(),
                entidad.getVersion());
    }
}
