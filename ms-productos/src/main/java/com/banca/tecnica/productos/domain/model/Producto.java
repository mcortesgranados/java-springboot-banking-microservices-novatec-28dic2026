package com.banca.tecnica.productos.domain.model;

import com.banca.tecnica.productos.domain.exception.DatosInvalidosException;
import com.banca.tecnica.productos.domain.exception.ProductoInactivoException;

import java.time.Instant;
import java.util.UUID;

/**
 * Agregado raíz del catálogo (PRD-01, PRD-04, PRD-05; RN-01 a RN-04).
 *
 * <p>El código es inmutable (RN-01), el estado solo cambia con {@link #desactivar()} y
 * {@link #reactivar()} (PRD-05) y un producto INACTIVO no se actualiza (RN-04).
 * El agregado no conoce Spring ni JPA: las fechas son {@link Instant} y el dinero, BigDecimal.</p>
 */
public class Producto {

    private static final int NOMBRE_MAX = 120;
    private static final int DESCRIPCION_MAX = 500;

    private final UUID id;
    private final CodigoProducto codigo;
    private String nombre;
    private final TipoProducto tipo;
    private String descripcion;
    private TasaInteres tasaAnual;
    private Monto montoMinimo;
    private Moneda moneda;
    private EstadoProducto estado;
    private final Instant creadoEn;
    private Instant actualizadoEn;
    private final long version;

    private Producto(UUID id, CodigoProducto codigo, String nombre, TipoProducto tipo, String descripcion,
                     TasaInteres tasaAnual, Monto montoMinimo, Moneda moneda, EstadoProducto estado,
                     Instant creadoEn, Instant actualizadoEn, long version) {
        this.id = id;
        this.codigo = codigo;
        this.nombre = nombre;
        this.tipo = tipo;
        this.descripcion = descripcion;
        this.tasaAnual = tasaAnual;
        this.montoMinimo = montoMinimo;
        this.moneda = moneda;
        this.estado = estado;
        this.creadoEn = creadoEn;
        this.actualizadoEn = actualizadoEn;
        this.version = version;
    }

    /**
     * Fábrica estática del alta (§4.1). Construye los objetos de valor, comprueba la moneda
     * según el tipo (RN-03) y el estado no nulo; asigna id y fechas y nace con version 0.
     */
    public static Producto registrar(RegistrarProductoCmd datos) {
        if (datos == null) {
            throw new DatosInvalidosException("Los datos del producto son obligatorios.");
        }
        CodigoProducto codigo = new CodigoProducto(datos.codigo());
        String nombre = validarNombre(datos.nombre());
        TipoProducto tipo = validarTipo(datos.tipo());
        String descripcion = validarDescripcion(datos.descripcion());
        TasaInteres tasa = new TasaInteres(datos.tasaAnual());
        Monto monto = new Monto(datos.montoMinimo());
        Moneda moneda = validarMoneda(datos.moneda());
        EstadoProducto estado = datos.estado();
        if (estado == null) {
            throw new DatosInvalidosException("El estado del producto es obligatorio.");
        }
        validarMonedaPermitida(tipo, moneda);
        Instant ahora = Instant.now();
        return new Producto(UUID.randomUUID(), codigo, nombre, tipo, descripcion, tasa, monto, moneda, estado,
                ahora, ahora, 0L);
    }

    /**
     * Reconstruye el agregado desde persistencia (decisión: la usa el mapper de JPA en F2).
     * No aplica reglas de negocio: los datos ya pasaron por {@link #registrar} o {@link #actualizar}.
     */
    public static Producto rehidratar(UUID id, CodigoProducto codigo, String nombre, TipoProducto tipo,
                                      String descripcion, TasaInteres tasaAnual, Monto montoMinimo, Moneda moneda,
                                      EstadoProducto estado, Instant creadoEn, Instant actualizadoEn, long version) {
        return new Producto(id, codigo, nombre, tipo, descripcion, tasaAnual, montoMinimo, moneda, estado,
                creadoEn, actualizadoEn, version);
    }

    /**
     * Actualiza los datos editables (§4.1). Primero {@code validarActualizable()} (RN-04: 409 si
     * no está ACTIVO); después valida los valores nuevos y reemplaza nombre, descripción, tasa,
     * monto mínimo y moneda. No toca código, tipo ni estado (RN-01).
     */
    public void actualizar(ActualizarProductoCmd datos) {
        if (datos == null) {
            throw new DatosInvalidosException("Los datos de la actualización son obligatorios.");
        }
        validarActualizable();
        String nombreNuevo = validarNombre(datos.nombre());
        String descripcionNueva = validarDescripcion(datos.descripcion());
        TasaInteres tasaNueva = new TasaInteres(datos.tasaAnual());
        Monto montoNuevo = new Monto(datos.montoMinimo());
        Moneda monedaNueva = validarMoneda(datos.moneda());
        validarMonedaPermitida(this.tipo, monedaNueva);
        this.nombre = nombreNuevo;
        this.descripcion = descripcionNueva;
        this.tasaAnual = tasaNueva;
        this.montoMinimo = montoNuevo;
        this.moneda = monedaNueva;
        this.actualizadoEn = Instant.now();
    }

    /** Pasa a INACTIVO sin borrar la fila (PRD-05). Si ya estaba INACTIVO no hace nada. */
    public void desactivar() {
        if (estaActivo()) {
            this.estado = EstadoProducto.INACTIVO;
            this.actualizadoEn = Instant.now();
        }
    }

    /** INACTIVO → ACTIVO (UC-06). Si ya estaba ACTIVO no hace nada. */
    public void reactivar() {
        if (!estaActivo()) {
            this.estado = EstadoProducto.ACTIVO;
            this.actualizadoEn = Instant.now();
        }
    }

    public boolean estaActivo() {
        return estado == EstadoProducto.ACTIVO;
    }

    private void validarActualizable() {
        if (!estaActivo()) {
            throw new ProductoInactivoException();
        }
    }

    /** RN-03: el tipo debe admitir la moneda. La usan registrar() y actualizar() con los valores candidatos. */
    private static void validarMonedaPermitida(TipoProducto tipo, Moneda moneda) {
        if (!tipo.admite(moneda)) {
            throw new DatosInvalidosException("Un producto en USD solo puede ser cuenta de ahorros o CDT.");
        }
    }

    private static String validarNombre(String nombre) {
        if (nombre == null || nombre.isBlank() || nombre.length() > NOMBRE_MAX) {
            throw new DatosInvalidosException("El nombre del producto es obligatorio y no puede superar los 120 caracteres.");
        }
        return nombre;
    }

    private static String validarDescripcion(String descripcion) {
        if (descripcion == null || descripcion.isBlank() || descripcion.length() > DESCRIPCION_MAX) {
            throw new DatosInvalidosException("La descripción del producto es obligatoria y no puede superar los 500 caracteres.");
        }
        return descripcion;
    }

    private static TipoProducto validarTipo(TipoProducto tipo) {
        if (tipo == null) {
            throw new DatosInvalidosException("El tipo de producto es obligatorio.");
        }
        return tipo;
    }

    private static Moneda validarMoneda(Moneda moneda) {
        if (moneda == null) {
            throw new DatosInvalidosException("La moneda es obligatoria.");
        }
        return moneda;
    }

    public UUID id() {
        return id;
    }

    public CodigoProducto codigo() {
        return codigo;
    }

    public String nombre() {
        return nombre;
    }

    public TipoProducto tipo() {
        return tipo;
    }

    public String descripcion() {
        return descripcion;
    }

    public TasaInteres tasaAnual() {
        return tasaAnual;
    }

    public Monto montoMinimo() {
        return montoMinimo;
    }

    public Moneda moneda() {
        return moneda;
    }

    public EstadoProducto estado() {
        return estado;
    }

    public Instant creadoEn() {
        return creadoEn;
    }

    public Instant actualizadoEn() {
        return actualizadoEn;
    }

    public long version() {
        return version;
    }
}
