package com.banca.tecnica.productos.infrastructure.config;

import com.github.benmanes.caffeine.cache.Caffeine;
import org.springframework.cache.CacheManager;
import org.springframework.cache.annotation.EnableCaching;
import org.springframework.cache.caffeine.CaffeineCacheManager;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;

import java.time.Duration;

/**
 * Caché del catálogo (§10.1, PA-02, RN-06). Caffeine en memoria, una sola caché
 * {@code productos} con 1000 entradas y {@code ttl} de 10 minutos; es una dependencia
 * local, no un servidor, así que el compose no gana contenedores.
 */
@Configuration
@EnableCaching
public class CacheConfig {

    /** Nombre de la caché; coincide con el de {@code @Cacheable}/{@code @CacheEvict} del servicio. */
    public static final String CACHE_PRODUCTOS = "productos";
    /** Tiempo de vida de cada entrada (atributo ttl publicado en §10.1). */
    public static final Duration TTL = Duration.ofMinutes(10);
    private static final long TAMANO_MAXIMO = 1000L;

    @Bean
    public CacheManager cacheManager() {
        CaffeineCacheManager gestor = new CaffeineCacheManager(CACHE_PRODUCTOS);
        gestor.setCaffeine(Caffeine.newBuilder().maximumSize(TAMANO_MAXIMO).expireAfterWrite(TTL));
        return gestor;
    }
}
