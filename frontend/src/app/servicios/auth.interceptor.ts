import { HttpInterceptorFn } from '@angular/common/http';
import { inject } from '@angular/core';
import { SesionService } from './sesion.service';

/** Cabecera publicada de correlación (§3.4), la misma que esperan gateway y servicios. */
export const CABECERA_CORRELACION = 'X-Correlation-Id';

/**
 * Interceptor funcional de la SPA (F11-T3, PA-06, PA-07, §13). Clona cada petición y le
 * añade:
 * <ul>
 *   <li>{@code Authorization: Bearer <token>} con el token de {@link SesionService}; si no
 *       hay token la petición sale igual y el gateway contestará 401.</li>
 *   <li>{@code X-Correlation-Id} con un UUID nuevo por llamada
 *       ({@code crypto.randomUUID()}), que el gateway respeta y devuelve en la respuesta.</li>
 * </ul>
 * No conoce URLs de microservicios: las peticiones van siempre a `/api` (en desarrollo las
 * reenvía `proxy.conf.json`; en el contenedor, nginx).
 */
export const authInterceptor: HttpInterceptorFn = (peticion, siguiente) => {
  const sesion = inject(SesionService);
  const token = sesion.token();
  const cabeceras: Record<string, string> = {
    [CABECERA_CORRELACION]: crypto.randomUUID(),
  };
  if (token) {
    cabeceras['Authorization'] = `Bearer ${token}`;
  }
  return siguiente(peticion.clone({ setHeaders: cabeceras }));
};
