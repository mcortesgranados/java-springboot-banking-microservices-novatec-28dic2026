package com.banca.tecnica.productos.infrastructure.persistence;

import com.banca.tecnica.productos.domain.exception.CodigoDuplicadoException;
import com.banca.tecnica.productos.domain.model.CodigoProducto;
import com.banca.tecnica.productos.domain.model.FiltroProducto;
import com.banca.tecnica.productos.domain.model.Producto;
import com.banca.tecnica.productos.domain.port.out.ProductoRepository;
import org.springframework.dao.DataIntegrityViolationException;
import org.springframework.data.domain.Page;
import org.springframework.data.domain.PageRequest;
import org.springframework.data.domain.Pageable;
import org.springframework.data.domain.Sort;
import org.springframework.stereotype.Repository;

import java.util.Optional;

/**
 * Adaptador de salida JPA del puerto {@link ProductoRepository} (§4.1, §8.3).
 *
 * <p>{@code guardar} hace {@code saveAndFlush} para que la versión y las fechas vuelvan al
 * agregado en la misma transacción, y traduce la violación de {@code uq_producto_codigo}
 * a {@link CodigoDuplicadoException} (409 CODIGO_DUPLICADO), que es lo que espera el
 * manejador de errores en F3.</p>
 */
@Repository
public class ProductoJpaAdapter implements ProductoRepository {

    private static final String UQ_CODIGO = "uq_producto_codigo";
    private static final Sort ORDEN_POR_CODIGO = Sort.by("codigo").ascending();

    private final ProductoJpaRepository jpaRepository;

    public ProductoJpaAdapter(ProductoJpaRepository jpaRepository) {
        this.jpaRepository = jpaRepository;
    }

    @Override
    public Producto guardar(Producto producto) {
        try {
            ProductoEntity guardada = jpaRepository.saveAndFlush(ProductoMapper.aEntidad(producto));
            return ProductoMapper.aDominio(guardada);
        } catch (DataIntegrityViolationException ex) {
            if (menciona(ex, UQ_CODIGO)) {
                throw new CodigoDuplicadoException(producto.codigo().valor());
            }
            throw ex;
        }
    }

    @Override
    public Optional<Producto> buscar(String codigo) {
        return jpaRepository.findByCodigo(codigo).map(ProductoMapper::aDominio);
    }

    @Override
    public boolean existePorCodigo(CodigoProducto codigo) {
        return jpaRepository.existsByCodigo(codigo.valor());
    }

    @Override
    public Page<Producto> listar(FiltroProducto criterios, Pageable page) {
        Pageable orden = page.isUnpaged() || page.getSort().isSorted()
                ? page
                : PageRequest.of(page.getPageNumber(), page.getPageSize(), ORDEN_POR_CODIGO);
        return jpaRepository.findAll(ProductoEspecificaciones.desde(criterios), orden)
                .map(ProductoMapper::aDominio);
    }

    private static boolean menciona(Throwable error, String texto) {
        for (Throwable actual = error; actual != null; actual = actual.getCause()) {
            if (actual.getMessage() != null && actual.getMessage().contains(texto)) {
                return true;
            }
        }
        return false;
    }
}
