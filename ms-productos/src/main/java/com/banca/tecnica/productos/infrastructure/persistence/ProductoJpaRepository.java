package com.banca.tecnica.productos.infrastructure.persistence;

import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.data.jpa.repository.JpaSpecificationExecutor;

import java.util.Optional;
import java.util.UUID;

/**
 * Repositorio Spring Data de la tabla {@code producto} (§8.3). Solo lo usa
 * {@link ProductoJpaAdapter}; el resto de la aplicación ve el puerto del dominio.
 */
public interface ProductoJpaRepository extends JpaRepository<ProductoEntity, UUID>,
        JpaSpecificationExecutor<ProductoEntity> {

    Optional<ProductoEntity> findByCodigo(String codigo);

    boolean existsByCodigo(String codigo);
}
