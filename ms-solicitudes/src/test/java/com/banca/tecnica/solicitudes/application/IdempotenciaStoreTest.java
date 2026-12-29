package com.banca.tecnica.solicitudes.application;

import com.banca.tecnica.solicitudes.infrastructure.persistence.EventoProcesadoRepository;
import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.extension.ExtendWith;
import org.mockito.Mock;
import org.mockito.junit.jupiter.MockitoExtension;

import java.time.Instant;
import java.util.UUID;
import java.util.concurrent.atomic.AtomicInteger;

import static org.assertj.core.api.Assertions.assertThat;
import static org.mockito.ArgumentMatchers.any;
import static org.mockito.ArgumentMatchers.eq;
import static org.mockito.Mockito.verify;
import static org.mockito.Mockito.verifyNoMoreInteractions;
import static org.mockito.Mockito.when;

/**
 * Pruebas unitarias de {@link IdempotenciaStore} (F9-T2, §7.3, PA-04): con el repositorio
 * simulado se comprueba que la acción solo corre cuando el INSERT en {@code evento_procesado}
 * devuelve 1 fila.
 */
@ExtendWith(MockitoExtension.class)
class IdempotenciaStoreTest {

    @Mock
    private EventoProcesadoRepository repositorio;

    private IdempotenciaStore montar() {
        return new IdempotenciaStore(repositorio);
    }

    @Test
    @DisplayName("evento nuevo: el insert devuelve 1, la acción se ejecuta una vez y procesarUnaVez devuelve true")
    void eventoNuevoEjecutaLaAccion() {
        UUID eventoId = UUID.randomUUID();
        UUID productoId = UUID.randomUUID();
        when(repositorio.insertarSiNoExiste(eq(eventoId), eq(productoId), any(Instant.class))).thenReturn(1);
        AtomicInteger ejecuciones = new AtomicInteger();

        boolean procesado = montar().procesarUnaVez(eventoId, productoId, ejecuciones::incrementAndGet);

        assertThat(procesado).isTrue();
        assertThat(ejecuciones.get()).isEqualTo(1);
        verify(repositorio).insertarSiNoExiste(eq(eventoId), eq(productoId), any(Instant.class));
        verifyNoMoreInteractions(repositorio);
    }

    @Test
    @DisplayName("evento repetido: el insert devuelve 0, la acción no se ejecuta y procesarUnaVez devuelve false")
    void eventoRepetidoNoEjecutaLaAccion() {
        UUID eventoId = UUID.randomUUID();
        UUID productoId = UUID.randomUUID();
        when(repositorio.insertarSiNoExiste(eq(eventoId), eq(productoId), any(Instant.class))).thenReturn(0);
        AtomicInteger ejecuciones = new AtomicInteger();

        boolean procesado = montar().procesarUnaVez(eventoId, productoId, ejecuciones::incrementAndGet);

        assertThat(procesado).isFalse();
        assertThat(ejecuciones.get()).isZero();
        verify(repositorio).insertarSiNoExiste(eq(eventoId), eq(productoId), any(Instant.class));
        verifyNoMoreInteractions(repositorio);
    }
}
