package com.banca.tecnica.productos.infrastructure.web;

import com.banca.tecnica.productos.domain.exception.CodigoDuplicadoException;
import com.banca.tecnica.productos.domain.exception.DatosInvalidosException;
import com.banca.tecnica.productos.domain.exception.ProductoNoEncontradoException;
import com.banca.tecnica.productos.domain.exception.VersionDesactualizadaException;
import com.banca.tecnica.productos.domain.model.EstadoProducto;
import com.banca.tecnica.productos.domain.model.FiltroProducto;
import com.banca.tecnica.productos.domain.model.Moneda;
import com.banca.tecnica.productos.domain.model.Producto;
import com.banca.tecnica.productos.domain.model.RegistrarProductoCmd;
import com.banca.tecnica.productos.domain.model.TipoProducto;
import com.banca.tecnica.productos.domain.port.in.GestionProductosUseCase;
import com.banca.tecnica.productos.infrastructure.config.SeguridadConfig;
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

import static org.assertj.core.api.Assertions.assertThat;
import static org.mockito.ArgumentMatchers.any;
import static org.mockito.ArgumentMatchers.eq;
import static org.mockito.Mockito.verify;
import static org.mockito.Mockito.verifyNoInteractions;
import static org.mockito.Mockito.when;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.delete;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.get;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.post;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.put;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.header;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.jsonPath;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.status;

/**
 * Pruebas del adaptador web (F3-T6, F4-T1, §12.1): {@code @WebMvcTest} con el controlador,
 * el {@link ManejadorErrores}, el {@link CorrelationIdFilter} y la {@link SeguridadConfig}
 * real; el caso de uso es un doble de Mockito. Los tokens son JWT HS256 firmados de verdad
 * con la misma clave de prueba que valida el {@code JwtDecoder} (mínimo 32 caracteres).
 * No levanta base de datos ni Kafka.
 */
@WebMvcTest(ProductoController.class)
@Import(SeguridadConfig.class)
@TestPropertySource(properties = {
        "jwt.secret=clave-de-prueba-para-hs256-0123456789abcdef",
        "jwt.issuer=banco-tecnica-test"
})
class ProductoControllerTest {

    private static final String SECRETO = "clave-de-prueba-para-hs256-0123456789abcdef";
    private static final String EMISOR = "banco-tecnica-test";

    private static final String ALTA = """
            {
              "codigo": "AHO-01",
              "nombre": "Cuenta de ahorros digital",
              "tipo": "CUENTA_AHORROS",
              "descripcion": "Cuenta sin cuota de manejo, apertura en linea.",
              "tasaAnual": 4.25,
              "montoMinimo": 50000.00,
              "moneda": "COP",
              "estado": "ACTIVO"
            }
            """;

    private static final String CAMBIO = """
            {
              "nombre": "Cuenta de ahorros digital plus",
              "descripcion": "Cuenta sin cuota de manejo, apertura en linea.",
              "tasaAnual": 4.50,
              "montoMinimo": 50000.00,
              "moneda": "COP",
              "version": 0
            }
            """;

    @Autowired
    private MockMvc mvc;

    @MockitoBean
    private GestionProductosUseCase casoUso;

    // ---------------------------------------------------------------- utilidades

    /** Firma un JWT HS256 con la clave de prueba: el rol va en la claim {@code roles}. */
    private static String firmar(String rol, String emisor, String secreto) {
        SecretKey clave = new SecretKeySpec(secreto.getBytes(StandardCharsets.UTF_8), "HmacSHA256");
        NimbusJwtEncoder codificador = new NimbusJwtEncoder(new ImmutableSecret<>(clave));
        Instant ahora = Instant.now();
        JwtClaimsSet claims = JwtClaimsSet.builder()
                .issuer(emisor)
                .subject("usuario-" + rol.toLowerCase())
                .issuedAt(ahora)
                .expiresAt(ahora.plusSeconds(3600))
                .claim("roles", List.of(rol))
                .build();
        JwsHeader cabecera = JwsHeader.with(MacAlgorithm.HS256).build();
        return "Bearer " + codificador.encode(JwtEncoderParameters.from(cabecera, claims)).getTokenValue();
    }

    /** Petición con un token válido del rol indicado. */
    private static RequestPostProcessor conRol(String rol) {
        return peticion -> {
            peticion.addHeader("Authorization", firmar(rol, EMISOR, SECRETO));
            return peticion;
        };
    }

    private static Producto productoActivo() {
        return Producto.registrar(new RegistrarProductoCmd("AHO-01", "Cuenta de ahorros digital",
                TipoProducto.CUENTA_AHORROS, "Cuenta sin cuota de manejo, apertura en linea.",
                new BigDecimal("4.25"), new BigDecimal("50000.00"), Moneda.COP, EstadoProducto.ACTIVO));
    }

    // ---------------------------------------------------------------- casos

    @Test
    @DisplayName("sin token, cualquier ruta responde 401 NO_AUTENTICADO con el ErrorRespuesta")
    void sinTokenDevuelve401() throws Exception {
        mvc.perform(get("/api/productos/AHO-01"))
                .andExpect(status().isUnauthorized())
                .andExpect(jsonPath("$.codigo").value("NO_AUTENTICADO"))
                .andExpect(jsonPath("$.mensaje").value("El token es obligatorio o no es válido."))
                .andExpect(jsonPath("$.correlationId").isString());
        mvc.perform(get("/api/productos"))
                .andExpect(status().isUnauthorized());
        mvc.perform(post("/api/productos").contentType(MediaType.APPLICATION_JSON).content(ALTA))
                .andExpect(status().isUnauthorized());
        verifyNoInteractions(casoUso);
    }

    @Test
    @DisplayName("un token con otra firma o con otro emisor responde 401")
    void tokenInvalidoDevuelve401() throws Exception {
        String otraFirma = firmar("ADMINISTRADOR", EMISOR, "otra-clave-distinta-0123456789abcdefghij");
        String otroEmisor = firmar("ADMINISTRADOR", "otro-emisor", SECRETO);

        mvc.perform(get("/api/productos/AHO-01").header("Authorization", otraFirma))
                .andExpect(status().isUnauthorized())
                .andExpect(jsonPath("$.codigo").value("NO_AUTENTICADO"));
        mvc.perform(get("/api/productos/AHO-01").header("Authorization", otroEmisor))
                .andExpect(status().isUnauthorized())
                .andExpect(jsonPath("$.codigo").value("NO_AUTENTICADO"));
        mvc.perform(get("/api/productos/AHO-01").header("Authorization", "Bearer no-es-un-jwt"))
                .andExpect(status().isUnauthorized());
        verifyNoInteractions(casoUso);
    }

    @Test
    @DisplayName("un CLIENTE recibe 403 SIN_PERMISO en POST, PUT y DELETE de productos y el caso de uso no se toca")
    void clienteNoPuedeGestionarProductos() throws Exception {
        mvc.perform(post("/api/productos").with(conRol("CLIENTE"))
                        .contentType(MediaType.APPLICATION_JSON).content(ALTA))
                .andExpect(status().isForbidden())
                .andExpect(jsonPath("$.codigo").value("SIN_PERMISO"));
        mvc.perform(put("/api/productos/AHO-01").with(conRol("CLIENTE"))
                        .contentType(MediaType.APPLICATION_JSON).content(CAMBIO))
                .andExpect(status().isForbidden())
                .andExpect(jsonPath("$.codigo").value("SIN_PERMISO"));
        mvc.perform(delete("/api/productos/AHO-01").with(conRol("CLIENTE")))
                .andExpect(status().isForbidden());
        verifyNoInteractions(casoUso);
    }

    @Test
    @DisplayName("un ADMINISTRADOR crea el producto: 201 con Location y el JSON del contrato")
    void administradorCreaYDevuelve201ConLocation() throws Exception {
        Producto creado = productoActivo();
        when(casoUso.registrar(any(RegistrarProductoCmd.class))).thenReturn(creado);

        mvc.perform(post("/api/productos").with(conRol("ADMINISTRADOR"))
                        .contentType(MediaType.APPLICATION_JSON).content(ALTA))
                .andExpect(status().isCreated())
                .andExpect(header().string("Location", "/api/productos/AHO-01"))
                .andExpect(jsonPath("$.id").value(creado.id().toString()))
                .andExpect(jsonPath("$.codigo").value("AHO-01"))
                .andExpect(jsonPath("$.nombre").value("Cuenta de ahorros digital"))
                .andExpect(jsonPath("$.tipo").value("CUENTA_AHORROS"))
                .andExpect(jsonPath("$.tasaAnual").value(4.25))
                .andExpect(jsonPath("$.montoMinimo").value(50000.00))
                .andExpect(jsonPath("$.moneda").value("COP"))
                .andExpect(jsonPath("$.estado").value("ACTIVO"))
                .andExpect(jsonPath("$.creadoEn").isString())
                .andExpect(jsonPath("$.version").value(0));

        ArgumentCaptor<RegistrarProductoCmd> captor = ArgumentCaptor.forClass(RegistrarProductoCmd.class);
        verify(casoUso).registrar(captor.capture());
        assertThat(captor.getValue().codigo()).isEqualTo("AHO-01");
        assertThat(captor.getValue().tipo()).isEqualTo(TipoProducto.CUENTA_AHORROS);
        assertThat(captor.getValue().estado()).isEqualTo(EstadoProducto.ACTIVO);
    }

    @Test
    @DisplayName("un cuerpo inválido responde 400 DATOS_INVALIDOS y no llega al caso de uso")
    void cuerpoInvalidoDevuelve400() throws Exception {
        String tasaAlta = ALTA.replace("4.25", "150.00");

        mvc.perform(post("/api/productos").with(conRol("ADMINISTRADOR"))
                        .contentType(MediaType.APPLICATION_JSON).content(tasaAlta))
                .andExpect(status().isBadRequest())
                .andExpect(jsonPath("$.codigo").value("DATOS_INVALIDOS"))
                .andExpect(jsonPath("$.mensaje").exists())
                .andExpect(jsonPath("$.correlationId").isString());
        verifyNoInteractions(casoUso);
    }

    @Test
    @DisplayName("un CLIENTE que pide estado INACTIVO recibe el listado con estado ACTIVO forzado")
    void clienteListaConEstadoForzadoActivo() throws Exception {
        when(casoUso.listar(any(FiltroProducto.class), any(Pageable.class)))
                .thenReturn(new PageImpl<>(List.of(productoActivo()), PageRequest.of(0, 20), 1));

        mvc.perform(get("/api/productos").with(conRol("CLIENTE"))
                        .param("estado", "INACTIVO").param("tipo", "CDT"))
                .andExpect(status().isOk())
                .andExpect(jsonPath("$.contenido[0].codigo").value("AHO-01"))
                .andExpect(jsonPath("$.pagina").value(0))
                .andExpect(jsonPath("$.tamano").value(20))
                .andExpect(jsonPath("$.totalElementos").value(1))
                .andExpect(jsonPath("$.totalPaginas").value(1));

        ArgumentCaptor<FiltroProducto> filtro = ArgumentCaptor.forClass(FiltroProducto.class);
        verify(casoUso).listar(filtro.capture(), eq(PageRequest.of(0, 20)));
        assertThat(filtro.getValue().estado()).isEqualTo(EstadoProducto.ACTIVO);
        assertThat(filtro.getValue().tipo()).isEqualTo(TipoProducto.CDT);
    }

    @Test
    @DisplayName("un ADMINISTRADOR sí puede filtrar por INACTIVO y por rango de tasa")
    void administradorListaRespetaElEstadoPedido() throws Exception {
        when(casoUso.listar(any(FiltroProducto.class), any(Pageable.class)))
                .thenReturn(new PageImpl<>(List.of(), PageRequest.of(0, 20), 0));

        mvc.perform(get("/api/productos").with(conRol("ADMINISTRADOR"))
                        .param("estado", "INACTIVO").param("tasaMin", "1.00").param("tasaMax", "9.00"))
                .andExpect(status().isOk())
                .andExpect(jsonPath("$.contenido").isEmpty());

        ArgumentCaptor<FiltroProducto> filtro = ArgumentCaptor.forClass(FiltroProducto.class);
        verify(casoUso).listar(filtro.capture(), eq(PageRequest.of(0, 20)));
        assertThat(filtro.getValue().estado()).isEqualTo(EstadoProducto.INACTIVO);
        assertThat(filtro.getValue().tasaMin()).isEqualByComparingTo("1.00");
        assertThat(filtro.getValue().tasaMax()).isEqualByComparingTo("9.00");
    }

    @Test
    @DisplayName("page negativa, size fuera de rango, tipo desconocido o rango invertido responden 400 DATOS_INVALIDOS")
    void parametrosInvalidosDevuelven400() throws Exception {
        mvc.perform(get("/api/productos").with(conRol("ADMINISTRADOR")).param("page", "-1"))
                .andExpect(status().isBadRequest())
                .andExpect(jsonPath("$.codigo").value("DATOS_INVALIDOS"));
        mvc.perform(get("/api/productos").with(conRol("ADMINISTRADOR")).param("size", "0"))
                .andExpect(status().isBadRequest())
                .andExpect(jsonPath("$.codigo").value("DATOS_INVALIDOS"));
        mvc.perform(get("/api/productos").with(conRol("ADMINISTRADOR")).param("size", "101"))
                .andExpect(status().isBadRequest())
                .andExpect(jsonPath("$.codigo").value("DATOS_INVALIDOS"));
        mvc.perform(get("/api/productos").with(conRol("ADMINISTRADOR")).param("tipo", "NO-EXISTE"))
                .andExpect(status().isBadRequest())
                .andExpect(jsonPath("$.codigo").value("DATOS_INVALIDOS"));

        when(casoUso.listar(any(FiltroProducto.class), any(Pageable.class)))
                .thenThrow(new DatosInvalidosException("tasaMin no puede ser mayor que tasaMax."));
        mvc.perform(get("/api/productos").with(conRol("ADMINISTRADOR"))
                        .param("tasaMin", "9.00").param("tasaMax", "1.00"))
                .andExpect(status().isBadRequest())
                .andExpect(jsonPath("$.codigo").value("DATOS_INVALIDOS"))
                .andExpect(jsonPath("$.mensaje").value("tasaMin no puede ser mayor que tasaMax."));
    }

    @Test
    @DisplayName("un producto inexistente responde 404 PRODUCTO_NO_ENCONTRADO con codigo, mensaje y correlationId")
    void productoInexistenteDevuelve404() throws Exception {
        when(casoUso.consultarPorCodigo("AHO-99")).thenThrow(new ProductoNoEncontradoException("AHO-99"));

        mvc.perform(get("/api/productos/AHO-99").with(conRol("CLIENTE"))
                        .header(CorrelationIdFilter.HEADER, "corr-123"))
                .andExpect(status().isNotFound())
                .andExpect(header().string(CorrelationIdFilter.HEADER, "corr-123"))
                .andExpect(jsonPath("$.codigo").value("PRODUCTO_NO_ENCONTRADO"))
                .andExpect(jsonPath("$.mensaje").value("No existe el producto con código AHO-99."))
                .andExpect(jsonPath("$.correlationId").value("corr-123"));
    }

    @Test
    @DisplayName("un código duplicado en el alta responde 409 CODIGO_DUPLICADO")
    void codigoDuplicadoDevuelve409() throws Exception {
        when(casoUso.registrar(any(RegistrarProductoCmd.class))).thenThrow(new CodigoDuplicadoException("AHO-01"));

        mvc.perform(post("/api/productos").with(conRol("ADMINISTRADOR"))
                        .contentType(MediaType.APPLICATION_JSON).content(ALTA))
                .andExpect(status().isConflict())
                .andExpect(jsonPath("$.codigo").value("CODIGO_DUPLICADO"))
                .andExpect(jsonPath("$.mensaje").value("Ya existe un producto con el código AHO-01."));
    }

    @Test
    @DisplayName("actualizar con una version vieja responde 409 VERSION_DESACTUALIZADA")
    void versionDesactualizadaDevuelve409() throws Exception {
        when(casoUso.actualizar(eq("AHO-01"), any())).thenThrow(new VersionDesactualizadaException());

        mvc.perform(put("/api/productos/AHO-01").with(conRol("ADMINISTRADOR"))
                        .contentType(MediaType.APPLICATION_JSON).content(CAMBIO))
                .andExpect(status().isConflict())
                .andExpect(jsonPath("$.codigo").value("VERSION_DESACTUALIZADA"));
    }

    @Test
    @DisplayName("desactivar responde 204 sin cuerpo y llama al caso de uso")
    void desactivarDevuelve204() throws Exception {
        mvc.perform(delete("/api/productos/AHO-01").with(conRol("ADMINISTRADOR")))
                .andExpect(status().isNoContent())
                .andExpect(header().doesNotExist("Content-Type"));

        verify(casoUso).desactivar("AHO-01");
    }
}
