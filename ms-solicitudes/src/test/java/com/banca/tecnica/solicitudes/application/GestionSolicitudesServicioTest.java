package com.banca.tecnica.solicitudes.application;

import com.banca.tecnica.solicitudes.domain.exception.CatalogoNoDisponibleException;
import com.banca.tecnica.solicitudes.domain.exception.DatosInvalidosException;
import com.banca.tecnica.solicitudes.domain.exception.SolicitudNoEncontradaException;
import com.banca.tecnica.solicitudes.domain.exception.SolicitudNoPendienteException;
import com.banca.tecnica.solicitudes.domain.exception.SolicitudPendienteDuplicadaException;
import com.banca.tecnica.solicitudes.domain.model.CodigoProducto;
import com.banca.tecnica.solicitudes.domain.model.CrearSolicitudCmd;
import com.banca.tecnica.solicitudes.domain.model.DocumentoCliente;
import com.banca.tecnica.solicitudes.domain.model.EstadoSolicitud;
import com.banca.tecnica.solicitudes.domain.model.Moneda;
import com.banca.tecnica.solicitudes.domain.model.MotivoRechazo;
import com.banca.tecnica.solicitudes.domain.model.ProductoConsultado;
import com.banca.tecnica.solicitudes.domain.model.Solicitud;
import com.banca.tecnica.solicitudes.domain.model.ValidadorSolicitud;
import com.banca.tecnica.solicitudes.domain.port.out.ProductoCatalogoPort;
import com.banca.tecnica.solicitudes.domain.port.out.SolicitudRepository;
import org.junit.jupiter.api.AfterEach;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.extension.ExtendWith;
import org.mockito.Mock;
import org.mockito.junit.jupiter.MockitoExtension;
import org.springframework.data.domain.Page;
import org.springframework.data.domain.PageImpl;
import org.springframework.data.domain.PageRequest;
import org.springframework.http.HttpStatus;
import org.springframework.security.access.AccessDeniedException;
import org.springframework.security.authentication.UsernamePasswordAuthenticationToken;
import org.springframework.security.core.authority.SimpleGrantedAuthority;
import org.springframework.security.core.context.SecurityContextHolder;

import java.math.BigDecimal;
import java.util.List;
import java.util.Optional;
import java.util.UUID;

import static org.assertj.core.api.Assertions.assertThat;
import static org.assertj.core.api.Assertions.assertThatThrownBy;
import static org.mockito.ArgumentMatchers.any;
import static org.mockito.ArgumentMatchers.eq;
import static org.mockito.Mockito.never;
import static org.mockito.Mockito.verify;
import static org.mockito.Mockito.verifyNoInteractions;
import static org.mockito.Mockito.when;

/**
 * Pruebas del servicio de aplicación con Mockito (§12.2, F8-T6): sin contexto de Spring, el
 * repositorio y el puerto del catálogo son dobles y el validador es el real. Cubren los casos
 * de creación y aprobación publicados y las reglas de visibilidad de un CLIENTE.
 */
@ExtendWith(MockitoExtension.class)
class GestionSolicitudesServicioTest {

    private static final DocumentoCliente DOC = new DocumentoCliente("1032456789");
    private static final CodigoProducto AHO = new CodigoProducto("AHO-01");

    @Mock
    private SolicitudRepository repositorio;

    @Mock
    private ProductoCatalogoPort catalogo;

    private GestionSolicitudesServicio servicio;

    @BeforeEach
    void montar() {
        servicio = new GestionSolicitudesServicio(repositorio, catalogo, new ValidadorSolicitud());
    }

    @AfterEach
    void limpiar() {
        SecurityContextHolder.clearContext();
    }

    // ---------------------------------------------------------------- datos de prueba

    private static CrearSolicitudCmd cmd(Moneda moneda) {
        return new CrearSolicitudCmd("1032456789", "AHO-01", new BigDecimal("200000.00"), moneda);
    }

    private static ProductoConsultado productoActivo() {
        return new ProductoConsultado("AHO-01", "Cuenta de ahorros digital", "COP",
                new BigDecimal("50000.00"), new BigDecimal("4.25"), true);
    }

    private static ProductoConsultado productoInactivo() {
        return new ProductoConsultado("AHO-01", "Cuenta de ahorros digital", "COP",
                new BigDecimal("50000.00"), new BigDecimal("4.25"), false);
    }

    private static Solicitud pendiente() {
        return Solicitud.crear(cmd(Moneda.COP), productoActivo());
    }

    private static void autenticarComo(String nombre, String rol) {
        SecurityContextHolder.getContext().setAuthentication(new UsernamePasswordAuthenticationToken(
                nombre, null, List.of(new SimpleGrantedAuthority("ROLE_" + rol))));
    }

    private void guardarDevuelveLoQueRecibe() {
        when(repositorio.guardar(any(Solicitud.class))).thenAnswer(invocacion -> invocacion.getArgument(0));
    }

    // ---------------------------------------------------------------- crear

    @Test
    @DisplayName("crearConProductoSimulado (RT-04): el catálogo devuelve el producto simulado y la solicitud queda PENDIENTE")
    void crearConProductoSimulado() {
        when(repositorio.existePendiente(DOC, AHO)).thenReturn(false);
        when(catalogo.obtenerProducto("AHO-01")).thenReturn(productoActivo());
        guardarDevuelveLoQueRecibe();

        Solicitud creada = servicio.crear(cmd(Moneda.COP));

        assertThat(creada.estado()).isEqualTo(EstadoSolicitud.PENDIENTE);
        assertThat(creada.motivoRechazo()).isNull();
        assertThat(creada.producto()).isEqualTo(productoActivo());
        assertThat(creada.documentoCliente()).isEqualTo(DOC);
        assertThat(creada.codigoProducto()).isEqualTo(AHO);
        verify(repositorio).existePendiente(DOC, AHO);
        verify(catalogo).obtenerProducto("AHO-01");
        verify(repositorio).guardar(creada);
    }

    @Test
    @DisplayName("crearSinProducto: el catálogo devuelve null → RECHAZADA PRODUCTO_NO_EXISTE sin instantánea")
    void crearSinProducto() {
        when(repositorio.existePendiente(DOC, AHO)).thenReturn(false);
        when(catalogo.obtenerProducto("AHO-01")).thenReturn(null);
        guardarDevuelveLoQueRecibe();

        Solicitud creada = servicio.crear(cmd(Moneda.COP));

        assertThat(creada.estado()).isEqualTo(EstadoSolicitud.RECHAZADA);
        assertThat(creada.motivoRechazo()).isEqualTo(MotivoRechazo.PRODUCTO_NO_EXISTE);
        assertThat(creada.producto()).isNull();
        verify(repositorio).guardar(creada);
    }

    @Test
    @DisplayName("crearMonedaDistinta: producto en COP y solicitud en USD → RECHAZADA MONEDA_NO_COINCIDE con instantánea")
    void crearMonedaDistinta() {
        when(repositorio.existePendiente(DOC, AHO)).thenReturn(false);
        when(catalogo.obtenerProducto("AHO-01")).thenReturn(productoActivo());
        guardarDevuelveLoQueRecibe();

        Solicitud creada = servicio.crear(cmd(Moneda.USD));

        assertThat(creada.estado()).isEqualTo(EstadoSolicitud.RECHAZADA);
        assertThat(creada.motivoRechazo()).isEqualTo(MotivoRechazo.MONEDA_NO_COINCIDE);
        assertThat(creada.producto()).isNotNull();
        assertThat(creada.producto().moneda()).isEqualTo("COP");
        verify(repositorio).guardar(creada);
    }

    @Test
    @DisplayName("crearDuplicada: existePendiente true → 409 SOLICITUD_PENDIENTE_DUPLICADA sin llamar al catálogo ni guardar")
    void crearDuplicada() {
        when(repositorio.existePendiente(DOC, AHO)).thenReturn(true);

        assertThatThrownBy(() -> servicio.crear(cmd(Moneda.COP)))
                .isInstanceOf(SolicitudPendienteDuplicadaException.class)
                .satisfies(e -> {
                    SolicitudPendienteDuplicadaException ex = (SolicitudPendienteDuplicadaException) e;
                    assertThat(ex.codigo()).isEqualTo("SOLICITUD_PENDIENTE_DUPLICADA");
                    assertThat(ex.httpStatus()).isEqualTo(HttpStatus.CONFLICT);
                });

        verify(catalogo, never()).obtenerProducto(any());
        verify(repositorio, never()).guardar(any());
    }

    @Test
    @DisplayName("crearCatalogoCaido: el puerto lanza CatalogoNoDisponibleException → 503 y no se guarda nada")
    void crearCatalogoCaido() {
        when(repositorio.existePendiente(DOC, AHO)).thenReturn(false);
        when(catalogo.obtenerProducto("AHO-01")).thenThrow(new CatalogoNoDisponibleException());

        assertThatThrownBy(() -> servicio.crear(cmd(Moneda.COP)))
                .isInstanceOf(CatalogoNoDisponibleException.class)
                .satisfies(e -> assertThat(((CatalogoNoDisponibleException) e).httpStatus())
                        .isEqualTo(HttpStatus.SERVICE_UNAVAILABLE));

        verify(repositorio, never()).guardar(any());
    }

    @Test
    @DisplayName("crear con el documento mal formado → 400 DATOS_INVALIDOS sin tocar repositorio ni catálogo")
    void crearDocumentoInvalido() {
        CrearSolicitudCmd invalido = new CrearSolicitudCmd("123", "AHO-01", new BigDecimal("200000.00"), Moneda.COP);

        assertThatThrownBy(() -> servicio.crear(invalido))
                .isInstanceOf(DatosInvalidosException.class)
                .hasMessageContaining("documento");

        verifyNoInteractions(repositorio);
        verifyNoInteractions(catalogo);
    }

    // ---------------------------------------------------------------- aprobar

    @Test
    @DisplayName("aprobarCerrada: 409 SOLICITUD_NO_PENDIENTE y no se llama al catálogo")
    void aprobarCerrada() {
        Solicitud aprobada = pendiente();
        aprobada.aprobar("asesor-01");
        when(repositorio.buscarPorId(aprobada.id())).thenReturn(Optional.of(aprobada));

        assertThatThrownBy(() -> servicio.aprobar(aprobada.id(), "asesor-02"))
                .isInstanceOf(SolicitudNoPendienteException.class)
                .satisfies(e -> assertThat(((SolicitudNoPendienteException) e).codigo())
                        .isEqualTo("SOLICITUD_NO_PENDIENTE"));

        verify(catalogo, never()).obtenerProducto(any());
        verify(repositorio, never()).guardar(any());
    }

    @Test
    @DisplayName("aprobar de una solicitud inexistente → 404 SOLICITUD_NO_ENCONTRADA")
    void aprobarInexistente() {
        UUID id = UUID.randomUUID();
        when(repositorio.buscarPorId(id)).thenReturn(Optional.empty());

        assertThatThrownBy(() -> servicio.aprobar(id, "asesor-01"))
                .isInstanceOf(SolicitudNoEncontradaException.class)
                .hasMessageContaining(id.toString());
        verifyNoInteractions(catalogo);
    }

    @Test
    @DisplayName("aprobarRevalidacionConMotivo: el producto ahora está INACTIVO → RECHAZADA PRODUCTO_INACTIVO, no APROBADA")
    void aprobarRevalidacionConMotivo() {
        Solicitud solicitud = pendiente();
        when(repositorio.buscarPorId(solicitud.id())).thenReturn(Optional.of(solicitud));
        when(catalogo.obtenerProducto("AHO-01")).thenReturn(productoInactivo());
        guardarDevuelveLoQueRecibe();

        Solicitud resultado = servicio.aprobar(solicitud.id(), "asesor-01");

        assertThat(resultado.estado()).isEqualTo(EstadoSolicitud.RECHAZADA);
        assertThat(resultado.motivoRechazo()).isEqualTo(MotivoRechazo.PRODUCTO_INACTIVO);
        assertThat(resultado.producto().activo()).isFalse();
        verify(repositorio).guardar(solicitud);
    }

    @Test
    @DisplayName("aprobarOk: revalida, refresca la instantánea y pasa a APROBADA sin motivo")
    void aprobarOk() {
        Solicitud solicitud = pendiente();
        ProductoConsultado renovado = new ProductoConsultado("AHO-01", "Cuenta de ahorros digital", "COP",
                new BigDecimal("60000.00"), new BigDecimal("4.50"), true);
        when(repositorio.buscarPorId(solicitud.id())).thenReturn(Optional.of(solicitud));
        when(catalogo.obtenerProducto("AHO-01")).thenReturn(renovado);
        guardarDevuelveLoQueRecibe();

        Solicitud resultado = servicio.aprobar(solicitud.id(), "asesor-01");

        assertThat(resultado.estado()).isEqualTo(EstadoSolicitud.APROBADA);
        assertThat(resultado.motivoRechazo()).isNull();
        assertThat(resultado.producto()).isEqualTo(renovado);
        assertThat(resultado.producto().tasaAnual()).isEqualByComparingTo("4.50");
        verify(repositorio).guardar(solicitud);
    }

    @Test
    @DisplayName("aprobar con el catálogo caído → 503, no guarda y la solicitud sigue PENDIENTE")
    void aprobarCatalogoCaido() {
        Solicitud solicitud = pendiente();
        when(repositorio.buscarPorId(solicitud.id())).thenReturn(Optional.of(solicitud));
        when(catalogo.obtenerProducto("AHO-01")).thenThrow(new CatalogoNoDisponibleException());

        assertThatThrownBy(() -> servicio.aprobar(solicitud.id(), "asesor-01"))
                .isInstanceOf(CatalogoNoDisponibleException.class);

        verify(repositorio, never()).guardar(any());
        assertThat(solicitud.estado()).isEqualTo(EstadoSolicitud.PENDIENTE);
    }

    // ---------------------------------------------------------------- consultar y listar

    @Test
    @DisplayName("consultar una solicitud inexistente → 404 SOLICITUD_NO_ENCONTRADA")
    void consultarInexistente() {
        UUID id = UUID.randomUUID();
        when(repositorio.buscarPorId(id)).thenReturn(Optional.empty());

        assertThatThrownBy(() -> servicio.consultar(id))
                .isInstanceOf(SolicitudNoEncontradaException.class)
                .satisfies(e -> {
                    SolicitudNoEncontradaException ex = (SolicitudNoEncontradaException) e;
                    assertThat(ex.codigo()).isEqualTo("SOLICITUD_NO_ENCONTRADA");
                    assertThat(ex.httpStatus()).isEqualTo(HttpStatus.NOT_FOUND);
                });
    }

    @Test
    @DisplayName("un CLIENTE consulta su propia solicitud y la ve; con el documento de otro recibe 403 SIN_PERMISO")
    void consultarSoloLaPropia() {
        Solicitud propia = pendiente();
        Solicitud ajena = Solicitud.crear(new CrearSolicitudCmd("999888777", "AHO-01",
                new BigDecimal("200000.00"), Moneda.COP), productoActivo());
        when(repositorio.buscarPorId(propia.id())).thenReturn(Optional.of(propia));
        when(repositorio.buscarPorId(ajena.id())).thenReturn(Optional.of(ajena));
        autenticarComo("1032456789", "CLIENTE");

        assertThat(servicio.consultar(propia.id()).id()).isEqualTo(propia.id());
        assertThatThrownBy(() -> servicio.consultar(ajena.id()))
                .isInstanceOf(AccessDeniedException.class)
                .hasMessage("Un cliente solo puede consultar sus propias solicitudes.");
    }

    @Test
    @DisplayName("un ASESOR ve cualquier solicitud")
    void asesorVeCualquiera() {
        Solicitud ajena = Solicitud.crear(new CrearSolicitudCmd("999888777", "AHO-01",
                new BigDecimal("200000.00"), Moneda.COP), productoActivo());
        when(repositorio.buscarPorId(ajena.id())).thenReturn(Optional.of(ajena));
        autenticarComo("usuario-asesor", "ASESOR");

        assertThat(servicio.consultar(ajena.id()).id()).isEqualTo(ajena.id());
    }

    @Test
    @DisplayName("listarPorCliente: el CLIENTE solo puede pedir su documento; el ASESOR, cualquiera")
    void listarRespetaElDocumentoDelCliente() {
        Page<Solicitud> pagina = new PageImpl<>(List.of(pendiente()), PageRequest.of(0, 20), 1);
        when(repositorio.listarPorCliente(eq(DOC), any())).thenReturn(pagina);
        DocumentoCliente otro = new DocumentoCliente("999888777");
        autenticarComo("1032456789", "CLIENTE");

        assertThat(servicio.listarPorCliente(DOC, PageRequest.of(0, 20))).isSameAs(pagina);
        assertThatThrownBy(() -> servicio.listarPorCliente(otro, PageRequest.of(0, 20)))
                .isInstanceOf(AccessDeniedException.class);
        verify(repositorio, never()).listarPorCliente(eq(otro), any());

        autenticarComo("usuario-asesor", "ASESOR");
        when(repositorio.listarPorCliente(eq(otro), any())).thenReturn(pagina);
        assertThat(servicio.listarPorCliente(otro, PageRequest.of(0, 20))).isSameAs(pagina);
    }

    // ---------------------------------------------------------------- evento ProductoDesactivado

    @Test
    @DisplayName("rechazarPendientes: devuelve las filas que informa el repositorio y no toca el catálogo")
    void rechazarPendientes() {
        UUID eventoId = UUID.randomUUID();
        when(repositorio.rechazarPendientes("AHO-01")).thenReturn(3);

        int afectadas = servicio.rechazarPendientes("AHO-01", eventoId);

        assertThat(afectadas).isEqualTo(3);
        verify(repositorio).rechazarPendientes("AHO-01");
        verifyNoInteractions(catalogo);
    }

    @Test
    @DisplayName("rechazarPendientes sin código de producto no llama al repositorio y devuelve 0")
    void rechazarPendientesSinCodigo() {
        assertThat(servicio.rechazarPendientes(null, UUID.randomUUID())).isZero();
        assertThat(servicio.rechazarPendientes("  ", UUID.randomUUID())).isZero();
        verifyNoInteractions(repositorio);
    }
}
