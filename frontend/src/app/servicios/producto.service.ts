import { HttpClient, HttpParams } from '@angular/common/http';
import { Injectable } from '@angular/core';
import { Observable, map } from 'rxjs';
import { FiltroCatalogo } from '../modelos/filtro-catalogo';
import { PaginaRespuesta } from '../modelos/pagina-respuesta';
import { Producto } from '../modelos/producto';

/**
 * Cliente HTTP del catálogo (§13, PA-11). Habla solo contra `/api/productos`: nunca contra
 * el puerto de un microservicio (en desarrollo lo reenvía `proxy.conf.json`; en el
 * contenedor, nginx; y el gateway reparte por prefijo).
 */
@Injectable({ providedIn: 'root' })
export class ProductoService {
  private readonly recurso = '/api/productos';

  constructor(private readonly http: HttpClient) {}

  /**
   * Listado filtrado (§5.3). El backend responde `PaginaRespuesta<Producto>`; aquí se
   * devuelve solo el contenido de la página pedida (página 0, 20 elementos por defecto),
   * que es lo que consume la tabla del catálogo.
   */
  listar(filtros: FiltroCatalogo = {}, pagina = 0, tamano = 20): Observable<Producto[]> {
    let parametros = new HttpParams().set('page', pagina).set('size', tamano);
    if (filtros.tipo) {
      parametros = parametros.set('tipo', filtros.tipo);
    }
    if (filtros.estado) {
      parametros = parametros.set('estado', filtros.estado);
    }
    if (filtros.tasaMin !== null && filtros.tasaMin !== undefined) {
      parametros = parametros.set('tasaMin', filtros.tasaMin);
    }
    if (filtros.tasaMax !== null && filtros.tasaMax !== undefined) {
      parametros = parametros.set('tasaMax', filtros.tasaMax);
    }
    return this.http
      .get<PaginaRespuesta<Producto>>(this.recurso, { params: parametros })
      .pipe(map((paginaRespuesta) => paginaRespuesta.contenido));
  }

  /** Consulta un producto por su código (§5.2). */
  obtener(codigo: string): Observable<Producto> {
    return this.http.get<Producto>(`${this.recurso}/${encodeURIComponent(codigo)}`);
  }
}
