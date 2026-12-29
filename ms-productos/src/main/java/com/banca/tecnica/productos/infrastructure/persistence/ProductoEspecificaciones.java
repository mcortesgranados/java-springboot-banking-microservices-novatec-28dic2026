package com.banca.tecnica.productos.infrastructure.persistence;

import com.banca.tecnica.productos.domain.model.EstadoProducto;
import com.banca.tecnica.productos.domain.model.FiltroProducto;
import com.banca.tecnica.productos.domain.model.TipoProducto;
import org.springframework.data.jpa.domain.Specification;

import java.math.BigDecimal;

/**
 * Criterios del listado del catálogo como {@link Specification} (§8.3, PRD-03): una por
 * criterio no nulo, combinadas con {@code and}. Un campo nulo de {@link FiltroProducto}
 * no añade predicado; el rango invertido lo rechaza antes el caso de uso, no la consulta.
 */
public final class ProductoEspecificaciones {

    private ProductoEspecificaciones() {
    }

    /** Construye la especificación completa del filtro; sin filtro equivale a "todo". */
    public static Specification<ProductoEntity> desde(FiltroProducto filtro) {
        Specification<ProductoEntity> spec = (root, query, cb) -> cb.conjunction();
        if (filtro == null) {
            return spec;
        }
        if (filtro.tipo() != null) {
            spec = spec.and(tipoEs(filtro.tipo()));
        }
        if (filtro.estado() != null) {
            spec = spec.and(estadoEs(filtro.estado()));
        }
        if (filtro.tasaMin() != null) {
            spec = spec.and(tasaMayorOIgual(filtro.tasaMin()));
        }
        if (filtro.tasaMax() != null) {
            spec = spec.and(tasaMenorOIgual(filtro.tasaMax()));
        }
        return spec;
    }

    public static Specification<ProductoEntity> tipoEs(TipoProducto tipo) {
        return (root, query, cb) -> cb.equal(root.get("tipo"), tipo);
    }

    public static Specification<ProductoEntity> estadoEs(EstadoProducto estado) {
        return (root, query, cb) -> cb.equal(root.get("estado"), estado);
    }

    public static Specification<ProductoEntity> tasaMayorOIgual(BigDecimal tasaMin) {
        return (root, query, cb) -> cb.greaterThanOrEqualTo(root.get("tasaAnual"), tasaMin);
    }

    public static Specification<ProductoEntity> tasaMenorOIgual(BigDecimal tasaMax) {
        return (root, query, cb) -> cb.lessThanOrEqualTo(root.get("tasaAnual"), tasaMax);
    }
}
