/** Monedas que admite el catálogo (RN-03). */
export type Moneda = 'COP' | 'USD';

/** Tipos de producto (PRD-01). */
export type TipoProducto =
  | 'CUENTA_AHORROS'
  | 'CUENTA_CORRIENTE'
  | 'CDT'
  | 'TARJETA_CREDITO'
  | 'CREDITO_CONSUMO';

/** Estados de un producto (PRD-05). */
export type EstadoProducto = 'ACTIVO' | 'INACTIVO';

/**
 * Producto tal como lo devuelve el catálogo (§5.1 a §5.4): los doce campos del
 * `ProductoResponse`, en camelCase, importes y tasa como números y fechas ISO-8601.
 */
export interface Producto {
  id: string;
  codigo: string;
  nombre: string;
  tipo: TipoProducto;
  descripcion: string;
  tasaAnual: number;
  montoMinimo: number;
  moneda: Moneda;
  estado: EstadoProducto;
  creadoEn: string;
  actualizadoEn: string;
  version: number;
}
