import { EstadoProducto, TipoProducto } from './producto';

/**
 * Criterios de búsqueda del catálogo (§5.3). Todos son opcionales: lo que venga en
 * `null` o `undefined` no se envía como parámetro. `tasaMin` y `tasaMax` acotan el rango
 * de la tasa anual.
 */
export interface FiltroCatalogo {
  tipo?: TipoProducto | null;
  estado?: EstadoProducto | null;
  tasaMin?: number | null;
  tasaMax?: number | null;
}

/** Filtro vacío: el que usa la pantalla al abrirse. */
export const FILTRO_CATALOGO_VACIO: FiltroCatalogo = {};
