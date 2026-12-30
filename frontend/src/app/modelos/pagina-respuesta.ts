/**
 * Sobre estable de paginación (§3.5): `pagina` empieza en 0, `tamano` por defecto 20
 * (máximo 100). Lo usan los listados de productos y de solicitudes.
 */
export interface PaginaRespuesta<T> {
  contenido: T[];
  pagina: number;
  tamano: number;
  totalElementos: number;
  totalPaginas: number;
}
