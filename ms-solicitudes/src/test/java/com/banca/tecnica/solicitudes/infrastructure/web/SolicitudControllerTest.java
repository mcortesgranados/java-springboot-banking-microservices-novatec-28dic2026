package com.banca.tecnica.solicitudes.infrastructure.web;

import com.banca.tecnica.solicitudes.domain.exception.CatalogoNoDisponibleException;
import com.banca.tecnica.solicitudes.domain.exception.SolicitudNoEncontradaException;
import com.banca.tecnica.solicitudes.domain.exception.SolicitudNoPendienteException;
import com.banca.tecnica.solicitudes.domain.exception.SolicitudPendienteDuplicadaException;
import com.banca.tecnica.solicitudes.domain.model.CrearSolicitudCmd;
import com.banca.tecnica.solicitudes.domain.model.DocumentoCliente;
import com.banca.tecnica.solicitudes.domain.model.Moneda;
import com.banca.tecnica.solicitudes.domain.model.MotivoRechazo;
import com.banca.tecnica.solicitudes.domain.model.ProductoConsultado;
import com.banca.tecnica.solicitudes.domain.model.Solicitud;
import com.banca.tecnica.solicitudes.domain.port.in.GestionSolicitudesUseCase;
import com.banca.tecnica.solicitudes.infrastructure.config.SeguridadConfig;
import com.nimbusds.jose.jwk.source.ImmutableSecret;
import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;
import org.mockito.ArgumentCaptor;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.autoconfigure.web.servlet.WebMvcTest;
import org.springframework.context.annotation.Import;
import org.springframework.data.domain.PageImpl;
import org.springframework.data.domain.PageRequest;
import org.springframework.data.domain.Pageable;
import org.springframework.http.MediaType;
import org.springframework.orm.ObjectOptimisticLockingFailureException;
import org.springframework.security.access.AccessDeniedException;
import org.springframework.security.oauth2.jose.jws.MacAlgorithm;
import org.springframework.security.oauth2.jwt.JwsHeader;
import org.springframework.security.oauth2.jwt.JwtClaimsSet;
import org.springframework.security.oauth2.jwt.JwtEncoderParameters;
import org.springframework.security.oauth2.jwt.NimbusJwtEncoder;
import org.springframework.test.context.TestPropertySource;
import org.springframework.test.context.bean.override.mockito.MockitoBean;
import org.springframework.test.web.servlet.MockMvc;
import org.springframework.test.web.servlet.request.RequestPostProcessor;

import javax.crypto.SecretKey;
import javax.crypto.spec.SecretKeySpec;
import java.math.BigDecimal;
import java.nio.charset.StandardCharsets;
import java.time.Instant;
import java.util.List;
import java.util.UUID;

import static org.assertj.core.api.Assertions.assertThat;
import static org.mockito.ArgumentMatchers.any;
import static org.mockito.ArgumentMatchers.eq;
import static org.mockito.Mockito.verify;
import static org.mockito.Mockito.verifyNoInteractions;
import static org.mockito.Mockito.when;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.get;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.post;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.header;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.jsonPath;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.status;

/**
 * Pruebas del adaptador web de solicitudes (F8-T6, §12.2): {@code @WebMvcTest} con el
 * controlador, el {@link ManejadorErrores}, el {@link CorrelationIdFilter} y la
 * {@link SeguridadConfig} real; el caso de uso es un doble de Mockito. Los tokens son JWT
 * HS256 firmados de verdad con la misma clave de prueba que valida el {@code JwtDecoder}.
 * No levanta base de datos ni Kafka.
 */
@WebMvcTest(SolicitudController.class)
@Import(SeguridadConfig.class)
@TestPropertySource(properties = {
        "jwt.secret=clave-de-prueba-para-hs256-0123456789abcdef",
        "jwt.issuer=banco-tecnica-test"
})
class SolicitudControllerTest {

    private static final String SECRETO = "clave-de-prueba-para-hs256-0123456789abcdef";
    private static final String EMISOR = "banco-tecnica-test";
    private static final UUID ID = UUID.fromString("5d6e7f80-1a2b-4c3d-9e4f-5a6b7c8d9e0f");

    private static final String ALTA = """
            {
              "documento": "1032456789",
              "codigoProducto": "AHO-01",
              "montoInicial": 200000.00,
              "moneda": "COP"
            }
            """;

    private static final ProductoConsultado INSTANTANEA = new ProductoConsultado("AHO-01",
            "Cuenta de ahorros digital", "COP", new BigDecimal("50000.00"), new BigDecimal("4.25"), true);

    @Autowired
    private MockMvc mvc;

    @MockitoBean
    private GestionSolicitudesUseCase casoUso;

    // ---------------------------------------------------------------- utilidades

    /** Firma un JWT HS256 con la clave de prueba: el rol va en la claim {@code roles} y el sub es el usuario. */
    private static String firmar(String rol) {
        SecretKey clave = new SecretKeySpec(SECRETO.getBytes(StandardCharsets.UTF_8), "HmacSHA256");
        NimbusJwtEncoder codificador = new NimbusJwtEncoder(new ImmutableSecret<>(clave));
        Instant ahora = Instant.now();
        JwtClaimsSet claims = JwtClaimsSet.builder()
                .issuer(EMISOR)
                .subject("usuario-" + rol.toLowerCase())
                .issuedAt(ahora)
                .expiresAt(ahora.plusSeconds(3600))
                .claim("roles", List.of(rol))
                .build();
        JwsHeader cabecera = JwsHeader.with(MacAlgorithm.HS256).build();
        return "Bearer " + codificador.encode(JwtEncoderParameters.from(cabecera, claims)).getTokenValue();
    }

    private static RequestPostProcessor conRol(String rol) {
        return peticion -> {
            peticion.addHeader("Authorization", firmar(rol));
            return peticion;
        };
    }

    private static Solicitud pendiente() {
        return Solicitud.crear(new CrearSolicitudCmd("1032456789", "AHO-01",
                new BigDecimal("200000.00"), Moneda.COP), INSTANTANEA);
    }

    // ---------------------------------------------------------------- seguridad

    @Test
    @DisplayName("sin token, cualquier ruta responde 401 NO_AUTENTICADO con el ErrorRespuesta")
    void sinTokenDevuelve401() throws Exception {
        mvc.perform(post("/api/solicitudes").contentType(MediaType.APPLICATION_JSON).content(ALTA))
                .andExpect(status().isUnauthorized())
                .andExpect(jsonPath("$.codigo").value("NO_AUTENTICADO"))
                .andExpect(jsonPath("$.mensaje").value("El token es obligatorio o no es válido."))
                .andExpect(jsonPath("$.correlationId").isString());
        mvc.perform(get("/api/solicitudes/" + ID))
                .andExpect(status().isUnauthorized());
        mvc.perform(get("/api/solicitudes").param("documento", "1032456789"))
                .andExpect(status().isUnauthorized());
        verifyNoInteractions(casoUso);
    }

    @Test
    @DisplayName("un CLIENTE en la aprobación recibe 403 SIN_PERMISO y el caso de uso no se toca")
    void clienteNoPuedeAprobar() throws Exception {
        mvc.perform(post("/api/solicitudes/" + ID + "/aprobacion").with(conRol("CLIENTE")))
                .andExpect(status().isForbidden())
                .andExpect(jsonPath("$.codigo").value("SIN_PERMISO"))
                .andExpect(jsonPath("$.mensaje").value("El rol del token no alcanza para esta operación."))
                .andExpect(jsonPath("$.correlationId").isString());
        verifyNoInteractions(casoUso);
    }

    @Test
    @DisplayName("un ASESOR no puede crear solicitudes: 403 SIN_PERMISO")
    void asesorNoPuedeCrear() throws Exception {
        mvc.perform(post("/api/solicitudes").with(conRol("ASESOR"))
                        .contentType(MediaType.APPLICATION_JSON).content(ALTA))
                .andExpect(status().isForbidden())
                .andExpect(jsonPath("$.codigo").value("SIN_PERMISO"));
        verifyNoInteractions(casoUso);
    }

    // ---------------------------------------------------------------- crear

    @Test
    @DisplayName("un CLIENTE crea: 201 con Location y el JSON del contrato en estado PENDIENTE")
    void clienteCreaYDevuelve201ConLocation() throws Exception {
        Solicitud creada = pendiente();
        when(casoUso.crear(any(CrearSolicitudCmd.class))).thenReturn(creada);

        mvc.perform(post("/api/solicitudes").with(conRol("CLIENTE"))
                        .contentType(MediaType.APPLICATION_JSON).content(ALTA))
                .andExpect(status().isCreated())
                .andExpect(header().string("Location", "/api/solicitudes/" + creada.id()))
                .andExpect(jsonPath("$.id").value(creada.id().toString()))
                .andExpect(jsonPath("$.documento").value("1032456789"))
                .andExpect(jsonPath("$.codigoProducto").value("AHO-01"))
                .andExpect(jsonPath("$.montoInicial").value(200000.00))
                .andExpect(jsonPath("$.moneda").value("COP"))
                .andExpect(jsonPath("$.estado").value("PENDIENTE"))
                .andExpect(jsonPath("$.motivoRechazo").doesNotExist())
                .andExpect(jsonPath("$.producto.codigo").value("AHO-01"))
                .andExpect(jsonPath("$.producto.nombre").value("Cuenta de ahorros digital"))
                .andExpect(jsonPath("$.producto.moneda").value("COP"))
                .andExpect(jsonPath("$.producto.montoMinimo").value(50000.00))
                .andExpect(jsonPath("$.producto.tasaAnual").value(4.25))
                .andExpect(jsonPath("$.producto.activo").value(true))
                .andExpect(jsonPath("$.creadoEn").isString())
                .andExpect(jsonPath("$.actualizadoEn").isString());

        ArgumentCaptor<CrearSolicitudCmd> captor = ArgumentCaptor.forClass(CrearSolicitudCmd.class);
        verify(casoUso).crear(captor.capture());
        assertThat(captor.getValue().documento()).isEqualTo("1032456789");
        assertThat(captor.getValue().codigoProducto()).isEqualTo("AHO-01");
        assertThat(captor.getValue().montoInicial()).isEqualByComparingTo("200000.00");
        assertThat(captor.getValue().moneda()).isEqualTo(Moneda.COP);
    }

    @Test
    @DisplayName("un rechazo por reglas también es 201: cuerpo con estado RECHAZADA, motivo y sin producto si no existe")
    void rechazoPorReglasTambienEs201() throws Exception {
        Solicitud rechazada = pendiente();
        rechazada.rechazar(MotivoRechazo.PRODUCTO_INACTIVO);
        when(casoUso.crear(any(CrearSolicitudCmd.class))).thenReturn(rechazada);

        mvc.perform(post("/api/solicitudes").with(conRol("CLIENTE"))
                        .contentType(MediaType.APPLICATION_JSON).content(ALTA))
                .andExpect(status().isCreated())
                .andExpect(header().string("Location", "/api/solicitudes/" + rechazada.id()))
                .andExpect(jsonPath("$.estado").value("RECHAZADA"))
                .andExpect(jsonPath("$.motivoRechazo").value("PRODUCTO_INACTIVO"))
                .andExpect(jsonPath("$.producto.activo").value(true));

        Solicitud sinProducto = Solicitud.crear(new CrearSolicitudCmd("1032456789", "AHO-99",
                new BigDecimal("200000.00"), Moneda.COP), null);
        sinProducto.rechazar(MotivoRechazo.PRODUCTO_NO_EXISTE);
        when(casoUso.crear(any(CrearSolicitudCmd.class))).thenReturn(sinProducto);

        mvc.perform(post("/api/solicitudes").with(conRol("CLIENTE"))
                        .contentType(MediaType.APPLICATION_JSON).content(ALTA.replace("AHO-01", "AHO-99")))
                .andExpect(status().isCreated())
                .andExpect(jsonPath("$.estado").value("RECHAZADA"))
                .andExpect(jsonPath("$.motivoRechazo").value("PRODUCTO_NO_EXISTE"))
                .andExpect(jsonPath("$.producto").doesNotExist());
    }

    @Test
    @DisplayName("un cuerpo inválido responde 400 DATOS_INVALIDOS y no llega al caso de uso")
    void cuerpoInvalidoDevuelve400() throws Exception {
        mvc.perform(post("/api/solicitudes").with(conRol("CLIENTE"))
                        .contentType(MediaType.APPLICATION_JSON).content(ALTA.replace("1032456789", "123")))
                .andExpect(status().isBadRequest())
                .andExpect(jsonPath("$.codigo").value("DATOS_INVALIDOS"))
                .andExpect(jsonPath("$.mensaje").exists())
                .andExpect(jsonPath("$.correlationId").isString());
        mvc.perform(post("/api/solicitudes").with(conRol("CLIENTE"))
                        .contentType(MediaType.APPLICATION_JSON).content(ALTA.replace("COP", "EUR")))
                .andExpect(status().isBadRequest())
                .andExpect(jsonPath("$.codigo").value("DATOS_INVALIDOS"));
        verifyNoInteractions(casoUso);
    }

    @Test
    @DisplayName("un duplicado responde 409 SOLICITUD_PENDIENTE_DUPLICADA con codigo, mensaje y el correlationId de la petición")
    void duplicadoDevuelve409ConLosTresCampos() throws Exception {
        when(casoUso.crear(any(CrearSolicitudCmd.class))).thenThrow(new SolicitudPendienteDuplicadaException());

        mvc.perform(post("/api/solicitudes").with(conRol("CLIENTE"))
                        .header(CorrelationIdFilter.HEADER, "corr-409")
                        .contentType(MediaType.APPLICATION_JSON).content(ALTA))
                .andExpect(status().isConflict())
                .andExpect(header().string(CorrelationIdFilter.HEADER, "corr-409"))
                .andExpect(jsonPath("$.codigo").value("SOLICITUD_PENDIENTE_DUPLICADA"))
                .andExpect(jsonPath("$.mensaje").value("El cliente ya tiene una solicitud pendiente para este producto."))
                .andExpect(jsonPath("$.correlationId").value("corr-409"));
    }

    @Test
    @DisplayName("un catálogo caído responde 503 CATALOGO_NO_DISPONIBLE con el correlationId de la petición")
    void catalogoCaidoDevuelve503() throws Exception {
        when(casoUso.crear(any(CrearSolicitudCmd.class))).thenThrow(new CatalogoNoDisponibleException());

        mvc.perform(post("/api/solicitudes").with(conRol("CLIENTE"))
                        .header(CorrelationIdFilter.HEADER, "corr-503")
                        .contentType(MediaType.APPLICATION_JSON).content(ALTA))
                .andExpect(status().isServiceUnavailable())
                .andExpect(jsonPath("$.codigo").value("CATALOGO_NO_DISPONIBLE"))
                .andExpect(jsonPath("$.mensaje").value("El catálogo de productos no está disponible. Intente de nuevo en unos minutos."))
                .andExpect(jsonPath("$.correlationId").value("corr-503"));
    }

    // ---------------------------------------------------------------- aprobar

    @Test
    @DisplayName("un ASESOR aprueba: 200 con estado APROBADA y el asesor es el sub del token")
    void asesorApruebaYDevuelve200() throws Exception {
        Solicitud aprobada = pendiente();
        aprobada.aprobar("usuario-asesor");
        when(casoUso.aprobar(ID, "usuario-asesor")).thenReturn(aprobada);

        mvc.perform(post("/api/solicitudes/" + ID + "/aprobacion").with(conRol("ASESOR")))
                .andExpect(status().isOk())
                .andExpect(jsonPath("$.id").value(aprobada.id().toString()))
                .andExpect(jsonPath("$.estado").value("APROBADA"))
                .andExpect(jsonPath("$.motivoRechazo").doesNotExist())
                .andExpect(jsonPath("$.producto.codigo").value("AHO-01"));

        verify(casoUso).aprobar(ID, "usuario-asesor");
    }

    @Test
    @DisplayName("si la revalidación da un motivo, la aprobación responde 200 con RECHAZADA y el motivo")
    void aprobacionRevalidadaDevuelve200ConRechazada() throws Exception {
        Solicitud rechazada = pendiente();
        rechazada.rechazar(MotivoRechazo.PRODUCTO_INACTIVO);
        when(casoUso.aprobar(ID, "usuario-asesor")).thenReturn(rechazada);

        mvc.perform(post("/api/solicitudes/" + ID + "/aprobacion").with(conRol("ASESOR")))
                .andExpect(status().isOk())
                .andExpect(jsonPath("$.estado").value("RECHAZADA"))
                .andExpect(jsonPath("$.motivoRechazo").value("PRODUCTO_INACTIVO"));
    }

    @Test
    @DisplayName("aprobar una solicitud ya cerrada responde 409 SOLICITUD_NO_PENDIENTE")
    void aprobarCerradaDevuelve409() throws Exception {
        when(casoUso.aprobar(ID, "usuario-asesor")).thenThrow(new SolicitudNoPendienteException());

        mvc.perform(post("/api/solicitudes/" + ID + "/aprobacion").with(conRol("ASESOR")))
                .andExpect(status().isConflict())
                .andExpect(jsonPath("$.codigo").value("SOLICITUD_NO_PENDIENTE"))
                .andExpect(jsonPath("$.mensaje").value("Solo se puede aprobar una solicitud pendiente."));
    }

    @Test
    @DisplayName("dos aprobaciones simultáneas: la que pierde el version recibe 409 VERSION_DESACTUALIZADA")
    void conflictoDeVersionDevuelve409() throws Exception {
        when(casoUso.aprobar(ID, "usuario-asesor"))
                .thenThrow(new ObjectOptimisticLockingFailureException("SolicitudEntity", ID));

        mvc.perform(post("/api/solicitudes/" + ID + "/aprobacion").with(conRol("ASESOR")))
                .andExpect(status().isConflict())
                .andExpect(jsonPath("$.codigo").value("VERSION_DESACTUALIZADA"));
    }

    // ---------------------------------------------------------------- consultar y listar

    @Test
    @DisplayName("una solicitud inexistente responde 404 SOLICITUD_NO_ENCONTRADA con codigo, mensaje y correlationId")
    void solicitudInexistenteDevuelve404() throws Exception {
        when(casoUso.consultar(ID)).thenThrow(new SolicitudNoEncontradaException(ID));

        mvc.perform(get("/api/solicitudes/" + ID).with(conRol("ASESOR"))
                        .header(CorrelationIdFilter.HEADER, "corr-404"))
                .andExpect(status().isNotFound())
                .andExpect(jsonPath("$.codigo").value("SOLICITUD_NO_ENCONTRADA"))
                .andExpect(jsonPath("$.mensaje").value("No existe la solicitud " + ID + "."))
                .andExpect(jsonPath("$.correlationId").value("corr-404"));
    }

    @Test
    @DisplayName("un CLIENTE consultando una solicitud ajena recibe 403 SIN_PERMISO con el mensaje del servicio")
    void clienteConsultandoSolicitudAjenaDevuelve403() throws Exception {
        when(casoUso.consultar(ID))
                .thenThrow(new AccessDeniedException("Un cliente solo puede consultar sus propias solicitudes."));

        mvc.perform(get("/api/solicitudes/" + ID).with(conRol("CLIENTE")))
                .andExpect(status().isForbidden())
                .andExpect(jsonPath("$.codigo").value("SIN_PERMISO"))
                .andExpect(jsonPath("$.mensaje").value("Un cliente solo puede consultar sus propias solicitudes."))
                .andExpect(jsonPath("$.correlationId").isString());
    }

    @Test
    @DisplayName("un id que no es UUID responde 400 DATOS_INVALIDOS")
    void idMalFormadoDevuelve400() throws Exception {
        mvc.perform(get("/api/solicitudes/no-es-un-uuid").with(conRol("ASESOR")))
                .andExpect(status().isBadRequest())
                .andExpect(jsonPath("$.codigo").value("DATOS_INVALIDOS"));
        verifyNoInteractions(casoUso);
    }

    @Test
    @DisplayName("el listado devuelve la página con el sobre PaginaRespuesta y el documento pedido")
    void listarDevuelvePagina() throws Exception {
        Solicitud solicitud = pendiente();
        when(casoUso.listarPorCliente(eq(new DocumentoCliente("1032456789")), any(Pageable.class)))
                .thenReturn(new PageImpl<>(List.of(solicitud), PageRequest.of(0, 20), 1));

        mvc.perform(get("/api/solicitudes").with(conRol("ASESOR")).param("documento", "1032456789"))
                .andExpect(status().isOk())
                .andExpect(jsonPath("$.contenido[0].id").value(solicitud.id().toString()))
                .andExpect(jsonPath("$.contenido[0].estado").value("PENDIENTE"))
                .andExpect(jsonPath("$.pagina").value(0))
                .andExpect(jsonPath("$.tamano").value(20))
                .andExpect(jsonPath("$.totalElementos").value(1))
                .andExpect(jsonPath("$.totalPaginas").value(1));

        verify(casoUso).listarPorCliente(new DocumentoCliente("1032456789"), PageRequest.of(0, 20));
    }

    @Test
    @DisplayName("listar sin documento, con documento mal formado o con paginación inválida responde 400 DATOS_INVALIDOS")
    void listarParametrosInvalidosDevuelve400() throws Exception {
        mvc.perform(get("/api/solicitudes").with(conRol("ASESOR")))
                .andExpect(status().isBadRequest())
                .andExpect(jsonPath("$.codigo").value("DATOS_INVALIDOS"));
        mvc.perform(get("/api/solicitudes").with(conRol("ASESOR")).param("documento", "12"))
                .andExpect(status().isBadRequest())
                .andExpect(jsonPath("$.codigo").value("DATOS_INVALIDOS"));
        mvc.perform(get("/api/solicitudes").with(conRol("ASESOR"))
                        .param("documento", "1032456789").param("page", "-1"))
                .andExpect(status().isBadRequest())
                .andExpect(jsonPath("$.codigo").value("DATOS_INVALIDOS"));
        mvc.perform(get("/api/solicitudes").with(conRol("ASESOR"))
                        .param("documento", "1032456789").param("size", "0"))
                .andExpect(status().isBadRequest())
                .andExpect(jsonPath("$.codigo").value("DATOS_INVALIDOS"));
        mvc.perform(get("/api/solicitudes").with(conRol("ASESOR"))
                        .param("documento", "1032456789").param("size", "101"))
                .andExpect(status().isBadRequest())
                .andExpect(jsonPath("$.codigo").value("DATOS_INVALIDOS"));
        verifyNoInteractions(casoUso);
    }
}
