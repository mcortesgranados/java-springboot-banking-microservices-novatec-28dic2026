package com.banca.tecnica.productos.domain.port.out;

import com.banca.tecnica.productos.domain.model.CodigoProducto;
import com.banca.tecnica.productos.domain.model.FiltroProducto;
import com.banca.tecnica.productos.domain.model.Producto;
import org.springframework.data.domain.Page;
import org.springframework.data.domain.Pageable;

import java.util.Optional;

/**
 * Puerto de salida de persistencia del catálogo (diagrama de clases 3). Lo implementa
 * ProductoJpaAdapter en F2. {@code guardar} hace flush para que la versión nueva vuelva
 * al agregado en la misma transacción (§4.1).
 */
public interface ProductoRepository {

    Producto guardar(Producto producto);

    Optional<Producto> buscar(String codigo);

    boolean existePorCodigo(CodigoProducto codigo);

    Page<Producto> listar(FiltroProducto criterios, Pageable page);
}
