import { Moneda } from './producto';

/** Estados de una solicitud (diagrama de estados de la solicitud). */
export type EstadoSolicitud = 'PENDIENTE' | 'APROBADA' | 'RECHAZADA';

/** Motivos por los que una solicitud puede nacer o quedar RECHAZADA (§5.6, §5.7). */
export type MotivoRechazo =
  | 'PRODUCTO_NO_EXISTE'
  | 'PRODUCTO_INACTIVO'
  | 'MONEDA_NO_COINCIDE'
  | 'MONTO_INSUFICIENTE'
  | 'PRODUCTO_DESACTIVADO';

/** Instantánea del producto copiada en la solicitud (§5.6): solo estos seis campos. */
export interface ProductoResumen {
  codigo: string;
  nombre: string;
  moneda: Moneda;
  montoMinimo: number;
  tasaAnual: number;
  activo: boolean;
}

/**
 * Solicitud tal como la devuelven las cuatro rutas de solicitudes (§5.6 a §5.9).
 * `producto` es anulable: es `null` cuando el motivo es `PRODUCTO_NO_EXISTE`.
 */
export interface Solicitud {
  id: string;
  documento: string;
  codigoProducto: string;
  montoInicial: number;
  moneda: Moneda;
  estado: EstadoSolicitud;
  motivoRechazo: MotivoRechazo | null;
  producto: ProductoResumen | null;
  creadoEn: string;
  actualizadoEn: string;
}

/** Cuerpo de `POST /api/solicitudes` (§5.6). El código del producto y el documento son texto. */
export interface NuevaSolicitud {
  documento: string;
  codigoProducto: string;
  montoInicial: number;
  moneda: Moneda;
}
