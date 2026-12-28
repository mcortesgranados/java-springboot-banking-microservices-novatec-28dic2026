# -*- coding: utf-8 -*-
"""Diagrama de clases 6 — frontend Angular (PA-11)."""
import svgkit as k

W, H = 1120, 540


def build(uid='cd6'):
    s = [k.svg_open(W, H, uid, 'Clases del frontend Angular'), k.defs(uid)]
    s.append(f'<rect x="0" y="0" width="{W}" height="{H}" fill="#ffffff"/>')
    s.append(k.label(34, 34, 'Frontend Angular · catálogo y formulario de solicitud (PA-11)', size=11.0, color='#0f4c8a', anchor='start', bold=True))

    a, _ = k.cbox(30, 70, 330, 'CatalogoComponent', 'adapter', 'componente Angular', uid=uid,
                  attrs=['- productos: Producto[]', '- filtro: FiltroCatalogo'],
                  methods=['+ ngOnInit(): void', '+ buscar(filtro): void', '+ abrirSolicitud(codigo): void'])
    s.append(a)
    b, _ = k.cbox(30, 280, 330, 'SolicitudFormComponent', 'adapter', 'componente Angular', uid=uid,
                  attrs=['- form: FormGroup', '- enviando: boolean'],
                  methods=['+ enviar(): void', '- manejarError(respuesta): void'])
    s.append(b)
    c, _ = k.cbox(400, 70, 330, 'ProductoService', 'service', 'servicio Angular', uid=uid,
                  attrs=['- http: HttpClient'],
                  methods=['+ listar(filtros): Observable<Producto[]>', '+ obtener(codigo): Observable<Producto>'])
    s.append(c)
    d, _ = k.cbox(400, 280, 330, 'SolicitudService', 'service', 'servicio Angular', uid=uid,
                  attrs=['- http: HttpClient'],
                  methods=['+ crear(solicitud): Observable<Solicitud>', '+ listar(doc): Observable<Solicitud[]>'])
    s.append(d)
    e, _ = k.cbox(756, 70, 340, 'AuthInterceptor', 'infra', 'interceptor HTTP', uid=uid,
                  methods=['+ interceptar(req, next): Observable', '- adjuntarToken(req): void'])
    s.append(e)

    s.append(k.conn([(360, 140), (400, 140)], color='#4b6d92', width=1.3, dash='6 4', end='open', uid=uid))
    s.append(k.conn([(360, 350), (400, 350)], color='#4b6d92', width=1.3, dash='6 4', end='open', uid=uid))
    s.append(k.conn([(730, 140), (756, 140)], color='#4b6d92', width=1.3, dash='6 4', end='open', uid=uid))
    s.append(k.conn([(730, 340), (790, 166)], color='#4b6d92', width=1.3, dash='6 4', end='open', uid=uid))

    n, _ = k.note(400, 458, 640, [
        'AuthInterceptor añade Authorization: Bearer <token> y X-Correlation-Id a cada llamada;',
        'todo el tráfico va al API Gateway (PA-05) y nunca directo a los microservicios.',
    ], title='contrato con el backend')
    s.append(n)

    s.append(k.legend(30, 458, 340, [
        ('dash', 'Dependencia «usa»'),
    ]))
    s.append('</svg>')
    return '\n'.join(s)
