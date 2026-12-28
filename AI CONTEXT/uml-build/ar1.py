# -*- coding: utf-8 -*-
"""Arquitectura 1 - vista de componentes: frontend, gateway, dos microservicios, dos bases y el broker (DIA-01)."""
import arkit as a
import svgkit as k

W = 1200

NOTE_JWT = [
    'El gateway valida firma, vigencia y emisor,',
    'y el rol con JwtGlobalFilter. Cada servicio',
    'vuelve a exigir el rol en el endpoint:',
    '@PreAuthorize("hasRole(\'ADMINISTRADOR\')")',
    'en productos y ASESOR en la aprobación.',
]


def build(uid='ar1'):
    o = [k.svg_open(W, 728, uid, 'Arquitectura: frontend Angular, API Gateway, microservicios de productos y de solicitudes, sus bases de datos y Kafka'), a.defs(uid)]
    o.append(f'<rect x="0" y="0" width="{W}" height="728" fill="#ffffff"/>')
    o.append(k.label(40, 32, 'Arquitectura · vista de componentes (DIA-01)', size=11.0, color='#0f4c8a', anchor='start', bold=True))
    o.append(k.label(40, 50, 'Dos microservicios con su base de datos, el broker de mensajería, el API Gateway como entrada única y la SPA Angular. Los puertos son los del docker compose.', size=9.6, anchor='start'))

    # nodos
    b, _ = a.box(28, 116, 128, 'Navegador', None, ['cliente · asesor', '· administrador'], kind='ui', uid=uid)
    o.append(b)
    f, _ = a.box(196, 96, 262, 'frontend', 'ANGULAR · NGINX', ['CatalogoComponent', 'SolicitudFormComponent', 'AuthInterceptor', 'ProductoService · SolicitudService'], kind='fe', port=':4200', uid=uid)
    o.append(f)
    g, _ = a.box(518, 96, 296, 'api-gateway', 'SPRING CLOUD GATEWAY', ['RutasGateway (application.yml)', 'JwtGlobalFilter → valida firma y rol'], kind='edge', port=':8080', uid=uid)
    o.append(g)
    n, _ = k.note(862, 96, 302, NOTE_JWT, title='PA-06 · JWT en dos capas')
    o.append(n)
    p, ph = a.box(110, 330, 390, 'ms-productos', 'MS PRODUCTOS · SPRING BOOT 3', ['ProductoController', 'GestionProductosServicio', 'ProductoJpaAdapter', 'KafkaEventoPublisher', 'CacheConfig · SeguridadConfig'], kind='svc', port=':8081', uid=uid)
    o.append(p)
    s, sh = a.box(700, 330, 420, 'ms-solicitudes', 'MS SOLICITUDES · SPRING BOOT 3', ['SolicitudController', 'ProductoDesactivadoListener', 'GestionSolicitudesServicio', 'SolicitudJpaAdapter', 'ProductoClienteRest (RestClient + CB)', 'IdempotenciaStore'], kind='svc', port=':8082', uid=uid)
    o.append(s)

    # navegador -> frontend -> gateway
    o.append(a.arrow([(156, 154), (196, 154)], uid=uid))
    o.append(a.lab(176, 145, 'HTTP', size=8.6))
    o.append(a.arrow([(458, 150), (518, 150)], uid=uid))
    o.append(a.lab(488, 141, '/api/**', size=8.6, mono=True))
    # gateway -> servicios
    o.append(a.arrow([(666, 182), (666, 290), (305, 290), (305, 330)], uid=uid))
    o.append(a.arrow([(666, 290), (910, 290), (910, 330)], uid=uid))
    o.append(a.lab(478, 282, '/api/productos/**', size=8.8, mono=True))
    o.append(a.lab(790, 282, '/api/solicitudes/**', size=8.8, mono=True))

    # REST interno ms-solicitudes -> ms-productos
    o.append(a.arrow([(700, 434), (500, 434)], uid=uid, color='#0f4c8a', end='b'))
    for i, (txt, mono) in enumerate([('REST · GET /api/productos/{codigo}', True), ('cabecera X-Correlation-Id', True), ('timeout 2 s · 2 reintentos', False), ('circuit breaker · fallback → 503', False)]):
        o.append(a.lab(600, 372 + i * 13.5, txt, size=8.4, mono=mono))

    # servicios -> bases
    o.append(a.arrow([(300, 330 + ph), (300, 560)], uid=uid))
    o.append(a.lab(308, 512, 'JPA · JDBC', size=8.8, anchor='start'))
    o.append(a.arrow([(905, 330 + sh), (905, 560)], uid=uid))
    o.append(a.lab(913, 522, 'JPA · JDBC', size=8.8, anchor='start'))
    d1, _ = a.db(170, 560, 250, 'db-productos', 'PostgreSQL 16 · :5432')
    d2, _ = a.db(765, 560, 250, 'db-solicitudes', 'PostgreSQL 16 · :5432')
    o.append(d1)
    o.append(d2)
    kf, _ = a.db(486, 566, 186, 'kafka', 'productos.eventos', kind='broker')
    o.append(kf)

    # eventos: productos -> kafka -> solicitudes
    o.append(a.arrow([(430, 330 + ph), (430, 500), (550, 500), (550, 566)], uid=uid, color='#a15c07', end='r'))
    o.append(a.lab(438, 493, 'publica', size=8.6, anchor='start', color='#8a4a06'))
    o.append(a.arrow([(610, 566), (610, 500), (800, 500), (800, 330 + sh)], uid=uid, color='#a15c07', end='r'))
    o.append(a.lab(705, 493, 'consume', size=8.6, color='#8a4a06'))

    # leyenda
    leg, _ = a.legend_row(110, 678, [(('#3f4f63'), 'Frontend'), ('#0b3d70', 'API Gateway'), ('#0f4c8a', 'Microservicio'), ('#0f766e', 'Base de datos'), ('#a15c07', 'Broker Kafka')])
    o.append(leg)

    o.append('</svg>')
    return '\n'.join(o)
