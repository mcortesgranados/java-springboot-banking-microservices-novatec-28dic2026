/**
 * Formato único de error (§3.2, RT-07): el mismo JSON que responden el gateway y los dos
 * servicios. `correlationId` es el `X-Correlation-Id` de la petición (puede faltar si la
 * respuesta no pasó por el gateway ni por un servicio, por eso es anulable).
 */
export interface ErrorRespuesta {
  codigo: string;
  mensaje: string;
  correlationId?: string | null;
}
