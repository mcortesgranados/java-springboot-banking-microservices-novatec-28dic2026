package com.banca.tecnica.solicitudes.domain.port.out;

import com.banca.tecnica.solicitudes.domain.model.ProductoConsultado;

/**
 * Puerto de salida hacia el catálogo de productos (COM-01, COM-03; diagrama de clases 4 y 5).
 * Lo implementa {@code ProductoClienteRest} en F7.
 *
 * <p>Contrato: devuelve la instantánea cuando el catálogo responde 200, {@code null} cuando
 * responde 404 ({@code PRODUCTO_NO_EXISTE}) y lanza {@code CatalogoNoDisponibleException} (503)
 * cuando no hay respuesta válida: timeout, reintentos agotados, 5xx o circuito abierto. El
 * fallback no devuelve un producto por defecto: la solicitud no se guarda ni se aprueba.</p>
 */
public interface ProductoCatalogoPort {

    ProductoConsultado obtenerProducto(String codigo);
}
