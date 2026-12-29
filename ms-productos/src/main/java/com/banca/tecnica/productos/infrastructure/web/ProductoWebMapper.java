package com.banca.tecnica.productos.infrastructure.web;

import com.banca.tecnica.productos.domain.model.ActualizarProductoCmd;
import com.banca.tecnica.productos.domain.model.Producto;
import com.banca.tecnica.productos.domain.model.RegistrarProductoCmd;
import com.banca.tecnica.productos.infrastructure.web.dto.PaginaRespuesta;
import com.banca.tecnica.productos.infrastructure.web.dto.ProductoActualizarRequest;
import com.banca.tecnica.productos.infrastructure.web.dto.ProductoRequest;
import com.banca.tecnica.productos.infrastructure.web.dto.ProductoResponse;
import org.springframework.data.domain.Page;

/**
 * Conversión entre el contrato HTTP y el dominio (§3.5): peticiones a comandos y agregados
 * a respuestas. No tiene lógica de negocio; los comandos los valida el dominio.
 */
public final class ProductoWebMapper {

    private ProductoWebMapper() {
    }

    public static RegistrarProductoCmd aCmd(ProductoRequest request) {
        return new RegistrarProductoCmd(
                request.codigo(),
                request.nombre(),
                request.tipo(),
                request.descripcion(),
                request.tasaAnual(),
                request.montoMinimo(),
                request.moneda(),
                request.estado());
    }

    public static ActualizarProductoCmd aCmd(ProductoActualizarRequest request) {
        return new ActualizarProductoCmd(
                request.nombre(),
                request.descripcion(),
                request.tasaAnual(),
                request.montoMinimo(),
                request.moneda(),
                request.version());
    }

    public static ProductoResponse aResponse(Producto producto) {
        return new ProductoResponse(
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

    public static PaginaRespuesta<ProductoResponse> aPagina(Page<Producto> pagina) {
        return PaginaRespuesta.desde(pagina, ProductoWebMapper::aResponse);
    }
}
