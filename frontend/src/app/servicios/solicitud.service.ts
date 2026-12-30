import { HttpClient, HttpParams } from '@angular/common/http';
import { Injectable } from '@angular/core';
import { Observable, map } from 'rxjs';
import { PaginaRespuesta } from '../modelos/pagina-respuesta';
import { NuevaSolicitud, Solicitud } from '../modelos/solicitud';

/**
 * Cliente HTTP de solicitudes (§13, PA-11). Habla solo contra `/api/solicitudes`; el
 * gateway es quien enruta y aplica la matriz de roles (crear es de CLIENTE, consultar es
 * de ASESOR y CLIENTE).
 */
@Injectable({ providedIn: 'root' })
export class SolicitudService {
  private readonly recurso = '/api/solicitudes';

  constructor(private readonly http: HttpClient) {}

  /** Crea una solicitud (§5.6). El backend responde 201 con la solicitud en su estado resultante. */
  crear(solicitud: NuevaSolicitud): Observable<Solicitud> {
    return this.http.post<Solicitud>(this.recurso, solicitud);
  }

  /**
   * Listado de solicitudes de un documento (§5.9). El backend responde una página; aquí
   * se devuelve su contenido (página 0, 20 elementos por defecto).
   */
  listar(documento: string, pagina = 0, tamano = 20): Observable<Solicitud[]> {
    const parametros = new HttpParams()
      .set('documento', documento)
      .set('page', pagina)
      .set('size', tamano);
    return this.http
      .get<PaginaRespuesta<Solicitud>>(this.recurso, { params: parametros })
      .pipe(map((paginaRespuesta) => paginaRespuesta.contenido));
  }
}
