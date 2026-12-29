package com.banca.tecnica.productos.domain.port.in;

import com.banca.tecnica.productos.domain.model.ActualizarProductoCmd;
import com.banca.tecnica.productos.domain.model.FiltroProducto;
import com.banca.tecnica.productos.domain.model.Producto;
import com.banca.tecnica.productos.domain.model.RegistrarProductoCmd;
import org.springframework.data.domain.Page;
import org.springframework.data.domain.Pageable;

/**
 * Puerto de entrada del catálogo (diagrama de clases 3). Lo implementa
 * GestionProductosServicio en F3 y lo consume ProductoController.
 *
 * <p>Nota: {@code Page} es de Spring Data porque así está publicada la firma
 * {@code listar(filtro, pagina): Page<Producto>} en el diagrama y en §4.1; el modelo
 * (domain.model) no importa Spring.</p>
 */
public interface GestionProductosUseCase {

    Producto registrar(RegistrarProductoCmd cmd);

    Producto consultarPorCodigo(String codigo);

    Page<Producto> listar(FiltroProducto filtro, Pageable pagina);

    Producto actualizar(String codigo, ActualizarProductoCmd cmd);

    void desactivar(String codigo);
}
