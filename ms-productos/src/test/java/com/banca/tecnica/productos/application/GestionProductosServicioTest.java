package com.banca.tecnica.productos.application;

import com.banca.tecnica.productos.domain.exception.CodigoDuplicadoException;
import com.banca.tecnica.productos.domain.exception.DatosInvalidosException;
import com.banca.tecnica.productos.domain.exception.ProductoNoEncontradoException;
import com.banca.tecnica.productos.domain.exception.VersionDesactualizadaException;
import com.banca.tecnica.productos.domain.model.ActualizarProductoCmd;
import com.banca.tecnica.productos.domain.model.CodigoProducto;
import com.banca.tecnica.productos.domain.model.EstadoProducto;
import com.banca.tecnica.productos.domain.model.FiltroProducto;
import com.banca.tecnica.productos.domain.model.Moneda;
import com.banca.tecnica.productos.domain.model.Producto;
import com.banca.tecnica.productos.domain.model.RegistrarProductoCmd;
import com.banca.tecnica.productos.domain.model.TipoProducto;
import com.banca.tecnica.productos.domain.port.out.Evento;
import com.banca.tecnica.productos.domain.port.out.ProductoEventoPublisher;
import com.banca.tecnica.productos.domain.port.out.ProductoRepository;
import org.junit.jupiter.api.AfterEach;
import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.extension.ExtendWith;
import org.mockito.ArgumentCaptor;
import org.mockito.InjectMocks;
import org.mockito.Mock;
import org.mockito.junit.jupiter.MockitoExtension;
import org.slf4j.MDC;
import org.springframework.data.domain.PageRequest;

import java.math.BigDecimal;
import java.util.Optional;

import static org.assertj.core.api.Assertions.assertThat;
import static org.assertj.core.api.Assertions.assertThatThrownBy;
import static org.mockito.ArgumentMatchers.any;
import static org.mockito.Mockito.never;
import static org.mockito.Mockito.verify;
import static org.mockito.Mockito.verifyNoInteractions;
import static org.mockito.Mockito.when;

/**
 * Pruebas del servicio de aplicación con Mockito (§12.1): sin contexto de Spring, los dos
 * puertos de salida son dobles. Cubren los cinco casos publicados más el rango invertido y
 * el 404 de la consulta.
 */
@ExtendWith(MockitoExtension.class)
class GestionProductosServicioTest {

    @Mock
    private ProductoRepository repositorio;

    @Mock
    private ProductoEventoPublisher eventos;

    @InjectMocks
    private GestionProductosServicio servicio;

    @AfterEach
    void limpiarMdc() {
        MDC.remove("correlationId");
    }

    private static RegistrarProductoCmd alta(EstadoProducto estado) {
        return new RegistrarProductoCmd("AHO-01", "Cuenta de ahorros digital", TipoProducto.CUENTA_AHORROS,
                "Cuenta sin cuota de manejo, apertura en línea.", new BigDecimal("4.25"), new BigDecimal("50000.00"),
                Moneda.COP, estado);
    }

    private static Producto producto(EstadoProducto estado) {
        return Producto.registrar(alta(estado));
    }

    private static ActualizarProductoCmd cambio(long version) {
        return new ActualizarProductoCmd("Cuenta plus", "Descripción nueva", new BigDecimal("4.50"),
                new BigDecimal("20000.00"), Moneda.COP, version);
    }

    @Test
    @DisplayName("existePorCodigo true → 409 CODIGO_DUPLICADO y no se llama a guardar")
    void registrarDuplicado() {
        when(repositorio.existePorCodigo(new CodigoProducto("AHO-01"))).thenReturn(true);

        assertThatThrownBy(() -> servicio.registrar(alta(EstadoProducto.ACTIVO)))
                .isInstanceOf(CodigoDuplicadoException.class)
                .hasMessageContaining("AHO-01")
                .satisfies(e -> assertThat(((CodigoDuplicadoException) e).codigo()).isEqualTo("CODIGO_DUPLICADO"));

        verify(repositorio, never()).guardar(any());
        verifyNoInteractions(eventos);
    }

    @Test
    @DisplayName("registrar guarda el agregado y no publica ningún evento")
    void registrarGuarda() {
        when(repositorio.existePorCodigo(any(CodigoProducto.class))).thenReturn(false);
        when(repositorio.guardar(any(Producto.class))).thenAnswer(invocacion -> invocacion.getArgument(0));

        Producto creado = servicio.registrar(alta(EstadoProducto.ACTIVO));

        assertThat(creado.estaActivo()).isTrue();
        assertThat(creado.codigo().valor()).isEqualTo("AHO-01");
        verify(repositorio).guardar(any(Producto.class));
        verifyNoInteractions(eventos);
    }

    @Test
    @DisplayName("actualizar con una version distinta → 409 VERSION_DESACTUALIZADA y no guarda")
    void actualizarVersionVieja() {
        Producto producto = producto(EstadoProducto.ACTIVO);
        when(repositorio.buscar("AHO-01")).thenReturn(Optional.of(producto));

        assertThatThrownBy(() -> servicio.actualizar("AHO-01", cambio(7L)))
                .isInstanceOf(VersionDesactualizadaException.class)
                .satisfies(e -> assertThat(((VersionDesactualizadaException) e).codigo())
                        .isEqualTo("VERSION_DESACTUALIZADA"));

        verify(repositorio, never()).guardar(any());
        assertThat(producto.nombre()).isEqualTo("Cuenta de ahorros digital");
    }

    @Test
    @DisplayName("desactivar un producto activo guarda y publica un Evento con id, código, instante y el correlationId del MDC")
    void desactivarPublicaEvento() {
        Producto producto = producto(EstadoProducto.ACTIVO);
        when(repositorio.buscar("AHO-01")).thenReturn(Optional.of(producto));
        when(repositorio.guardar(any(Producto.class))).thenAnswer(invocacion -> invocacion.getArgument(0));
        MDC.put("correlationId", "corr-de-prueba");

        servicio.desactivar("AHO-01");

        assertThat(producto.estaActivo()).isFalse();
        verify(repositorio).guardar(producto);
        ArgumentCaptor<Evento> captor = ArgumentCaptor.forClass(Evento.class);
        verify(eventos).publicar(captor.capture());
        Evento evento = captor.getValue();
        assertThat(evento.id()).isEqualTo(producto.id());
        assertThat(evento.codigoProducto()).isEqualTo("AHO-01");
        assertThat(evento.ocurridoEn()).isNotNull();
        assertThat(evento.correlationId()).isEqualTo("corr-de-prueba");
    }

    @Test
    @DisplayName("desactivar un producto que ya está INACTIVO no guarda ni publica")
    void desactivarInactivoNoPublica() {
        Producto producto = producto(EstadoProducto.INACTIVO);
        when(repositorio.buscar("AHO-01")).thenReturn(Optional.of(producto));

        servicio.desactivar("AHO-01");

        verify(repositorio, never()).guardar(any());
        verifyNoInteractions(eventos);
    }

    @Test
    @DisplayName("desactivar un código inexistente → 404 PRODUCTO_NO_ENCONTRADO")
    void desactivarInexistente() {
        when(repositorio.buscar("NO-01")).thenReturn(Optional.empty());

        assertThatThrownBy(() -> servicio.desactivar("NO-01"))
                .isInstanceOf(ProductoNoEncontradoException.class);
        verifyNoInteractions(eventos);
    }

    @Test
    @DisplayName("consultarPorCodigo inexistente → 404 PRODUCTO_NO_ENCONTRADO")
    void consultarInexistente() {
        when(repositorio.buscar("NO-01")).thenReturn(Optional.empty());

        assertThatThrownBy(() -> servicio.consultarPorCodigo("NO-01"))
                .isInstanceOf(ProductoNoEncontradoException.class)
                .hasMessageContaining("NO-01");
    }

    @Test
    @DisplayName("listar con tasaMin mayor que tasaMax → 400 DATOS_INVALIDOS sin tocar el repositorio")
    void listarRangoInvertido() {
        FiltroProducto invertido = new FiltroProducto(null, null, new BigDecimal("9.00"), new BigDecimal("1.00"));

        assertThatThrownBy(() -> servicio.listar(invertido, PageRequest.of(0, 20)))
                .isInstanceOf(DatosInvalidosException.class)
                .hasMessageContaining("tasaMin");
        verifyNoInteractions(repositorio);
    }
}
