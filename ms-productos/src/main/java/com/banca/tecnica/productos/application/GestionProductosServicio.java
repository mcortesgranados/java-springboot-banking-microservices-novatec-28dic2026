package com.banca.tecnica.productos.application;

import com.banca.tecnica.productos.domain.exception.CodigoDuplicadoException;
import com.banca.tecnica.productos.domain.exception.DatosInvalidosException;
import com.banca.tecnica.productos.domain.exception.ProductoNoEncontradoException;
import com.banca.tecnica.productos.domain.exception.VersionDesactualizadaException;
import com.banca.tecnica.productos.domain.model.ActualizarProductoCmd;
import com.banca.tecnica.productos.domain.model.CodigoProducto;
import com.banca.tecnica.productos.domain.model.FiltroProducto;
import com.banca.tecnica.productos.domain.model.Producto;
import com.banca.tecnica.productos.domain.model.RegistrarProductoCmd;
import com.banca.tecnica.productos.domain.port.in.GestionProductosUseCase;
import com.banca.tecnica.productos.domain.port.out.Evento;
import com.banca.tecnica.productos.domain.port.out.ProductoEventoPublisher;
import com.banca.tecnica.productos.domain.port.out.ProductoRepository;
import org.slf4j.MDC;
import org.springframework.cache.annotation.CacheEvict;
import org.springframework.cache.annotation.Cacheable;
import org.springframework.data.domain.Page;
import org.springframework.data.domain.Pageable;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.time.Instant;
import java.util.Optional;

/**
 * Servicio de aplicación del catálogo (§4.1): orquesta el agregado {@link Producto}, el
 * repositorio y el publicador de eventos. Depende solo de los puertos del dominio (PA-01).
 *
 * <p>Escrituras con {@code @Transactional} y lectura con {@code readOnly}; la caché
 * {@code productos} se lee en las dos consultas y se vacía entera en cada escritura
 * (PA-02: {@code @Cacheable}/{@code @CacheEvict}).</p>
 */
@Service
public class GestionProductosServicio implements GestionProductosUseCase {

    private static final String CACHE = "productos";
    private static final String MDC_CORRELACION = "correlationId";

    private final ProductoRepository repositorio;
    private final ProductoEventoPublisher eventos;

    public GestionProductosServicio(ProductoRepository repositorio, ProductoEventoPublisher eventos) {
        this.repositorio = repositorio;
        this.eventos = eventos;
    }

    /**
     * Alta (PRD-01). Primero valida el código y comprueba que no exista (409 CODIGO_DUPLICADO)
     * antes de construir el agregado; si la base se adelanta, la restricción única es la
     * última defensa. No publica evento.
     */
    @Override
    @Transactional
    @CacheEvict(value = CACHE, allEntries = true)
    public Producto registrar(RegistrarProductoCmd cmd) {
        if (cmd == null) {
            throw new DatosInvalidosException("Los datos del producto son obligatorios.");
        }
        CodigoProducto codigo = new CodigoProducto(cmd.codigo());
        if (repositorio.existePorCodigo(codigo)) {
            throw new CodigoDuplicadoException(codigo.valor());
        }
        return repositorio.guardar(Producto.registrar(cmd));
    }

    /** Consulta puntual por código; 404 PRODUCTO_NO_ENCONTRADO si no está. */
    @Override
    @Transactional(readOnly = true)
    @Cacheable(CACHE)
    public Producto consultarPorCodigo(String codigo) {
        return repositorio.buscar(codigo).orElseThrow(() -> new ProductoNoEncontradoException(codigo));
    }

    /**
     * Listado filtrado y paginado (PRD-03). Un rango invertido (tasaMin mayor que tasaMax)
     * se rechaza aquí con 400 DATOS_INVALIDOS, antes de llegar a la consulta.
     */
    @Override
    @Transactional(readOnly = true)
    @Cacheable(CACHE)
    public Page<Producto> listar(FiltroProducto filtro, Pageable pagina) {
        if (pagina == null) {
            throw new DatosInvalidosException("La paginación es obligatoria.");
        }
        FiltroProducto criterios = filtro == null ? FiltroProducto.vacio() : filtro;
        if (criterios.tasaMin() != null && criterios.tasaMax() != null
                && criterios.tasaMin().compareTo(criterios.tasaMax()) > 0) {
            throw new DatosInvalidosException("tasaMin no puede ser mayor que tasaMax.");
        }
        return repositorio.listar(criterios, pagina);
    }

    /**
     * Actualización (UC-04, RN-04). 404 si no existe; 409 VERSION_DESACTUALIZADA si la
     * versión que trae el comando no es la actual (comparación explícita, con el
     * {@code @Version} de JPA como respaldo); después {@code producto.actualizar(cmd)},
     * que exige estado ACTIVO.
     */
    @Override
    @Transactional
    @CacheEvict(value = CACHE, allEntries = true)
    public Producto actualizar(String codigo, ActualizarProductoCmd cmd) {
        if (cmd == null) {
            throw new DatosInvalidosException("Los datos de la actualización son obligatorios.");
        }
        Producto producto = repositorio.buscar(codigo).orElseThrow(() -> new ProductoNoEncontradoException(codigo));
        if (producto.version() != cmd.version()) {
            throw new VersionDesactualizadaException();
        }
        producto.actualizar(cmd);
        return repositorio.guardar(producto);
    }

    /**
     * Desactivación (UC-05, PRD-05, COM-02). Si el producto ya estaba inactivo termina sin
     * evento (DELETE idempotente). El {@code Evento} lleva el correlationId del MDC.
     */
    @Override
    @Transactional
    @CacheEvict(value = CACHE, allEntries = true)
    public void desactivar(String codigo) {
        Producto producto = repositorio.buscar(codigo).orElseThrow(() -> new ProductoNoEncontradoException(codigo));
        if (!producto.estaActivo()) {
            return;
        }
        producto.desactivar();
        repositorio.guardar(producto);
        eventos.publicar(new Evento(producto.id(), producto.codigo().valor(), Instant.now(),
                MDC.get(MDC_CORRELACION)));
    }

    /**
     * Reactivación (UC-06). En dominio existe; la ruta HTTP no está publicada (deuda 1 de §16.2),
     * por eso no está en {@link GestionProductosUseCase}.
     */
    @Transactional
    @CacheEvict(value = CACHE, allEntries = true)
    public Producto reactivar(String codigo) {
        Optional<Producto> encontrado = repositorio.buscar(codigo);
        Producto producto = encontrado.orElseThrow(() -> new ProductoNoEncontradoException(codigo));
        producto.reactivar();
        return repositorio.guardar(producto);
    }
}
