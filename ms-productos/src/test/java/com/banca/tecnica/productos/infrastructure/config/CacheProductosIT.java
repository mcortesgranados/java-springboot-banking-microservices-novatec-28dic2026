package com.banca.tecnica.productos.infrastructure.config;

import com.banca.tecnica.productos.application.GestionProductosServicio;
import com.banca.tecnica.productos.domain.model.ActualizarProductoCmd;
import com.banca.tecnica.productos.domain.model.EstadoProducto;
import com.banca.tecnica.productos.domain.model.Moneda;
import com.banca.tecnica.productos.domain.model.Producto;
import com.banca.tecnica.productos.domain.model.RegistrarProductoCmd;
import com.banca.tecnica.productos.domain.model.TipoProducto;
import com.banca.tecnica.productos.domain.port.in.GestionProductosUseCase;
import com.banca.tecnica.productos.domain.port.out.ProductoEventoPublisher;
import com.banca.tecnica.productos.domain.port.out.ProductoRepository;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.SpringBootConfiguration;
import org.springframework.boot.autoconfigure.EnableAutoConfiguration;
import org.springframework.boot.autoconfigure.flyway.FlywayAutoConfiguration;
import org.springframework.boot.autoconfigure.jdbc.DataSourceAutoConfiguration;
import org.springframework.boot.autoconfigure.orm.jpa.HibernateJpaAutoConfiguration;
import org.springframework.boot.autoconfigure.security.servlet.SecurityAutoConfiguration;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.cache.Cache;
import org.springframework.cache.CacheManager;
import org.springframework.cache.caffeine.CaffeineCache;
import org.springframework.context.annotation.Import;
import org.springframework.test.context.bean.override.mockito.MockitoBean;

import java.math.BigDecimal;
import java.time.Duration;
import java.util.Optional;

import static org.assertj.core.api.Assertions.assertThat;
import static org.mockito.ArgumentMatchers.any;
import static org.mockito.Mockito.times;
import static org.mockito.Mockito.verify;
import static org.mockito.Mockito.when;

/**
 * Prueba de la caché del catálogo (F4-T2, F4-T3; PA-02, RN-06). Levanta un contexto
 * mínimo —{@link CacheConfig} y {@link GestionProductosServicio} con el repositorio y el
 * publicador como dobles— para que actúen de verdad {@code @Cacheable} y {@code @CacheEvict}.
 */
@SpringBootTest(classes = CacheProductosIT.Configuracion.class, properties = "spring.main.web-application-type=none")
class CacheProductosIT {

    @SpringBootConfiguration
    @EnableAutoConfiguration(exclude = {
            DataSourceAutoConfiguration.class,
            HibernateJpaAutoConfiguration.class,
            FlywayAutoConfiguration.class,
            SecurityAutoConfiguration.class
    })
    @Import({CacheConfig.class, GestionProductosServicio.class})
    static class Configuracion {
    }

    @Autowired
    private GestionProductosUseCase servicio;

    @Autowired
    private CacheManager cacheManager;

    @MockitoBean
    private ProductoRepository repositorio;

    @MockitoBean
    private ProductoEventoPublisher eventos;

    @BeforeEach
    void vaciarCache() {
        Cache cache = cacheManager.getCache(CacheConfig.CACHE_PRODUCTOS);
        if (cache != null) {
            cache.clear();
        }
    }

    private static Producto producto() {
        return Producto.registrar(new RegistrarProductoCmd("AHO-01", "Cuenta de ahorros digital",
                TipoProducto.CUENTA_AHORROS, "Cuenta sin cuota de manejo, apertura en línea.",
                new BigDecimal("4.25"), new BigDecimal("50000.00"), Moneda.COP, EstadoProducto.ACTIVO));
    }

    @Test
    @DisplayName("dos consultas seguidas del mismo código llegan una sola vez al repositorio")
    void dosConsultasSeguidasLleganUnaVezAlRepositorio() {
        when(repositorio.buscar("AHO-01")).thenReturn(Optional.of(producto()));

        Producto primera = servicio.consultarPorCodigo("AHO-01");
        Producto segunda = servicio.consultarPorCodigo("AHO-01");

        assertThat(primera.nombre()).isEqualTo("Cuenta de ahorros digital");
        assertThat(segunda).isSameAs(primera);
        verify(repositorio, times(1)).buscar("AHO-01");
    }

    @Test
    @DisplayName("tras un PUT la siguiente consulta devuelve el valor nuevo y no el de la caché")
    void trasActualizarLaSiguienteConsultaDevuelveElValorNuevo() {
        Producto producto = producto();
        when(repositorio.buscar("AHO-01")).thenReturn(Optional.of(producto));
        when(repositorio.guardar(any(Producto.class))).thenAnswer(invocacion -> invocacion.getArgument(0));

        // primera consulta: llena la caché
        assertThat(servicio.consultarPorCodigo("AHO-01").nombre()).isEqualTo("Cuenta de ahorros digital");
        // el PUT vacía la caché entera (allEntries = true)
        servicio.actualizar("AHO-01", new ActualizarProductoCmd("Cuenta plus", "Descripción nueva",
                new BigDecimal("4.50"), new BigDecimal("50000.00"), Moneda.COP, 0L));
        // la siguiente consulta va al repositorio y ve el valor nuevo
        Producto tras = servicio.consultarPorCodigo("AHO-01");

        assertThat(tras.nombre()).isEqualTo("Cuenta plus");
        assertThat(tras.tasaAnual().valor()).isEqualByComparingTo("4.50");
        // una en la primera consulta, una en actualizar (busca la fila) y otra en la consulta tras el PUT
        verify(repositorio, times(3)).buscar("AHO-01");
    }

    @Test
    @DisplayName("la caché productos es Caffeine, con máximo 1000 entradas y ttl de 10 minutos")
    void cacheProductosConTtlDeDiezMinutos() {
        Cache cache = cacheManager.getCache(CacheConfig.CACHE_PRODUCTOS);

        assertThat(cache).isInstanceOf(CaffeineCache.class);
        com.github.benmanes.caffeine.cache.Cache<Object, Object> nativa =
                ((CaffeineCache) cache).getNativeCache();
        assertThat(nativa.policy().expireAfterWrite().orElseThrow().getExpiresAfter()).isEqualTo(Duration.ofMinutes(10));
        assertThat(nativa.policy().eviction().orElseThrow().getMaximum()).isEqualTo(1000L);
        assertThat(CacheConfig.TTL).isEqualTo(Duration.ofMinutes(10));
    }
}
