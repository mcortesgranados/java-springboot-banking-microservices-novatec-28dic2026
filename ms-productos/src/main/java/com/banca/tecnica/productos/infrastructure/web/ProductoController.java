package com.banca.tecnica.productos.infrastructure.web;

import com.banca.tecnica.productos.domain.exception.DatosInvalidosException;
import com.banca.tecnica.productos.domain.model.EstadoProducto;
import com.banca.tecnica.productos.domain.model.FiltroProducto;
import com.banca.tecnica.productos.domain.model.Producto;
import com.banca.tecnica.productos.domain.model.TipoProducto;
import com.banca.tecnica.productos.domain.port.in.GestionProductosUseCase;
import com.banca.tecnica.productos.infrastructure.web.dto.PaginaRespuesta;
import com.banca.tecnica.productos.infrastructure.web.dto.ProductoActualizarRequest;
import com.banca.tecnica.productos.infrastructure.web.dto.ProductoRequest;
import com.banca.tecnica.productos.infrastructure.web.dto.ProductoResponse;
import io.swagger.v3.oas.annotations.Operation;
import io.swagger.v3.oas.annotations.responses.ApiResponse;
import io.swagger.v3.oas.annotations.tags.Tag;
import jakarta.validation.Valid;
import org.springframework.data.domain.Page;
import org.springframework.data.domain.PageRequest;
import org.springframework.data.domain.Pageable;
import org.springframework.http.ResponseEntity;
import org.springframework.security.access.prepost.PreAuthorize;
import org.springframework.security.core.Authentication;
import org.springframework.security.core.context.SecurityContextHolder;
import org.springframework.web.bind.annotation.DeleteMapping;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.PutMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RestController;

import java.math.BigDecimal;
import java.net.URI;

/**
 * Adaptador de entrada REST del catálogo (§5.1 a §5.5, diagrama de clases 3). El
 * controlador solo traduce: delega en {@link GestionProductosUseCase} y declara el rol
 * con {@code @PreAuthorize}; el gateway repite la misma matriz.
 */
@RestController
@RequestMapping("/api/productos")
@Tag(name = "Productos", description = "Catálogo de productos financieros")
public class ProductoController {

    private static final String ADMINISTRADOR = "ROLE_ADMINISTRADOR";
    private static final int TAMANO_MIN = 1;
    private static final int TAMANO_MAX = 100;

    private final GestionProductosUseCase casoUso;

    public ProductoController(GestionProductosUseCase casoUso) {
        this.casoUso = casoUso;
    }

    /** §5.1: alta de producto. 201 con Location y el producto creado. */
    @PostMapping
    @PreAuthorize("hasRole('ADMINISTRADOR')")
    @Operation(summary = "Registra un producto", description = "Alta de producto (PRD-01). Solo ADMINISTRADOR.")
    @ApiResponse(responseCode = "201", description = "Producto creado; cabecera Location con su ruta")
    @ApiResponse(responseCode = "400", description = "DATOS_INVALIDOS")
    @ApiResponse(responseCode = "409", description = "CODIGO_DUPLICADO")
    public ResponseEntity<ProductoResponse> registrar(@Valid @RequestBody ProductoRequest request) {
        Producto creado = casoUso.registrar(ProductoWebMapper.aCmd(request));
        URI location = URI.create("/api/productos/" + creado.codigo().valor());
        return ResponseEntity.created(location).body(ProductoWebMapper.aResponse(creado));
    }

    /** §5.2: consulta por código. La usan el administrador, el asesor (token relay) y el cliente. */
    @GetMapping("/{codigo}")
    @PreAuthorize("hasAnyRole('ADMINISTRADOR', 'ASESOR', 'CLIENTE')")
    @Operation(summary = "Consulta un producto por código", description = "Devuelve el producto o 404 PRODUCTO_NO_ENCONTRADO.")
    @ApiResponse(responseCode = "200", description = "Producto encontrado")
    @ApiResponse(responseCode = "404", description = "PRODUCTO_NO_ENCONTRADO")
    public ProductoResponse consultarPorCodigo(@PathVariable String codigo) {
        return ProductoWebMapper.aResponse(casoUso.consultarPorCodigo(codigo));
    }

    /**
     * §5.3: listado filtrado y paginado, ordenado por código ascendente. Sin rol
     * ADMINISTRADOR el criterio estado se fuerza a ACTIVO (PRD-05).
     */
    @GetMapping
    @PreAuthorize("hasAnyRole('ADMINISTRADOR', 'CLIENTE')")
    @Operation(summary = "Lista el catálogo con filtros y paginación",
            description = "Filtros opcionales: tipo, estado, tasaMin, tasaMax. Un no administrador solo ve ACTIVO.")
    @ApiResponse(responseCode = "200", description = "Página de productos")
    @ApiResponse(responseCode = "400", description = "DATOS_INVALIDOS")
    public PaginaRespuesta<ProductoResponse> listar(
            @RequestParam(required = false) TipoProducto tipo,
            @RequestParam(required = false) EstadoProducto estado,
            @RequestParam(required = false) BigDecimal tasaMin,
            @RequestParam(required = false) BigDecimal tasaMax,
            @RequestParam(defaultValue = "0") int page,
            @RequestParam(defaultValue = "20") int size) {
        if (page < 0) {
            throw new DatosInvalidosException("page debe ser mayor o igual que 0.");
        }
        if (size < TAMANO_MIN || size > TAMANO_MAX) {
            throw new DatosInvalidosException("size debe estar entre 1 y 100.");
        }
        FiltroProducto filtro = new FiltroProducto(tipo, estado, tasaMin, tasaMax);
        if (!esAdministrador()) {
            filtro = filtro.conEstado(EstadoProducto.ACTIVO);
        }
        Pageable pagina = PageRequest.of(page, size);
        Page<Producto> resultado = casoUso.listar(filtro, pagina);
        return ProductoWebMapper.aPagina(resultado);
    }

    /** §5.4: actualización. 409 VERSION_DESACTUALIZADA si la versión no es la actual. */
    @PutMapping("/{codigo}")
    @PreAuthorize("hasRole('ADMINISTRADOR')")
    @Operation(summary = "Actualiza un producto", description = "Cambia nombre, descripción, tasa, monto y moneda; el código no se toca.")
    @ApiResponse(responseCode = "200", description = "Producto actualizado con version incrementada")
    @ApiResponse(responseCode = "404", description = "PRODUCTO_NO_ENCONTRADO")
    @ApiResponse(responseCode = "409", description = "PRODUCTO_INACTIVO o VERSION_DESACTUALIZADA")
    public ProductoResponse actualizar(@PathVariable String codigo, @Valid @RequestBody ProductoActualizarRequest request) {
        Producto actualizado = casoUso.actualizar(codigo, ProductoWebMapper.aCmd(request));
        return ProductoWebMapper.aResponse(actualizado);
    }

    /** §5.5: desactivación lógica. 204 siempre que exista; publica ProductoDesactivado si estaba activo. */
    @DeleteMapping("/{codigo}")
    @PreAuthorize("hasRole('ADMINISTRADOR')")
    @Operation(summary = "Desactiva un producto", description = "Pasa el producto a INACTIVO sin borrar la fila. Idempotente.")
    @ApiResponse(responseCode = "204", description = "Producto desactivado (o ya estaba inactivo)")
    @ApiResponse(responseCode = "404", description = "PRODUCTO_NO_ENCONTRADO")
    public ResponseEntity<Void> desactivar(@PathVariable String codigo) {
        casoUso.desactivar(codigo);
        return ResponseEntity.noContent().build();
    }

    private static boolean esAdministrador() {
        Authentication autenticacion = SecurityContextHolder.getContext().getAuthentication();
        return autenticacion != null && autenticacion.getAuthorities().stream()
                .anyMatch(autoridad -> ADMINISTRADOR.equals(autoridad.getAuthority()));
    }
}
