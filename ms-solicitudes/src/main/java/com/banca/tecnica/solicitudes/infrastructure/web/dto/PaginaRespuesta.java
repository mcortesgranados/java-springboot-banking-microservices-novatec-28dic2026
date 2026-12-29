package com.banca.tecnica.solicitudes.infrastructure.web.dto;

import org.springframework.data.domain.Page;

import java.util.List;
import java.util.function.Function;

/**
 * Sobre estable de paginación (§3.5, §5.9): {@code contenido}, {@code pagina} (desde 0),
 * {@code tamano}, {@code totalElementos} y {@code totalPaginas}. El controlador copia aquí el
 * {@link Page} que devuelve el caso de uso.
 */
public record PaginaRespuesta<T>(
        List<T> contenido,
        int pagina,
        int tamano,
        long totalElementos,
        int totalPaginas) {

    /** Copia la página de dominio y convierte cada elemento con {@code conversor}. */
    public static <D, T> PaginaRespuesta<T> desde(Page<D> page, Function<D, T> conversor) {
        return new PaginaRespuesta<>(
                page.getContent().stream().map(conversor).toList(),
                page.getNumber(),
                page.getSize(),
                page.getTotalElements(),
                page.getTotalPages());
    }
}
