# -*- coding: utf-8 -*-
"""Arquitectura 2 - los dos canales de comunicacion: REST sincrono y eventos (COM-01, COM-02, PA-03, PA-04)."""
import arkit as a
import svgkit as k

W = 1200
H = 790

PAYLOAD = [
    '{',
    '  "id": "9f1c2a7e-…",',
    '  "codigoProducto": "AHO-01",',
    '  "ocurridoEn": "2026-12-16T15:04:05Z",',
    '  "correlationId": "b7e2c9…"',
    '}',
]

NOTES = [
    ('Después del commit', [
        'Si la transacción falla no hay evento; si el',
        'broker está caído cuando se publica, el commit',
        'ya ocurrió y el evento se pierde. Es el riesgo',
        'que se declara en la secuencia 4: sin outbox.',
    ]),
    ('Idempotencia (PA-04)', [
        'La PK de evento_procesado es el id del evento:',
        'el primer INSERT gana y el reenvío choca con la',
        'clave. El INSERT y el rechazo de las pendientes',
        'van en la misma transacción.',
    ]),
    ('Correlación (PA-07)', [
        'correlationId viaja dentro del evento y se',
        'escribe en el MDC del consumidor: el mismo id',
        'aparece en los logs de los dos servicios y en',
        'el 503 del fallback.',
    ]),
]


def build(uid='ar2'):
    o = [k.svg_open(W, H, uid, 'Comunicacion entre microservicios: llamada REST sincrona al catalogo con circuit breaker y evento de desactivacion por Kafka con consumo idempotente'), a.defs(uid)]
    o.append(f'<rect x="0" y="0" width="{W}" height="{H}" fill="#ffffff"/>')
    o.append(k.label(40, 32, 'Cómo se comunican: REST para consultar, eventos para avisar', size=11.0, color='#0f4c8a', anchor='start', bold=True))
    o.append(k.label(40, 50, 'Dos canales con contratos distintos: la consulta al catálogo es síncrona y tiene fallback; la desactivación viaja como evento y se consume una sola vez.', size=9.6, anchor='start'))

    # ---- canal 1: REST
    o.append(a.card(36, 74, 1128, 240, 'CANAL 1 · REST síncrono · consultar el producto (COM-01)', 'PA-03 · PA-07'))
    c1, _ = a.box(58, 118, 258, 'ms-solicitudes', None, ['ProductoClienteRest', 'RestClient + CircuitBreakerFactory', 'RetryRegistry'], kind='svc', port=':8082', uid=uid)
    c2, _ = a.box(884, 118, 258, 'ms-productos', None, ['ProductoController', 'GestionProductosServicio', '@Cacheable("productos")'], kind='svc', port=':8081', uid=uid)
    o.append(c1)
    o.append(c2)
    o.append(a.arrow([(316, 152), (884, 152)], uid=uid, color='#0f4c8a', end='b'))
    o.append(a.lab(600, 143, 'GET /api/productos/{codigo}', size=9.2, mono=True, bg='#fbfdff'))
    o.append(a.lab(600, 174, 'cabecera X-Correlation-Id (CorrelationIdInterceptor)', size=8.4, mono=True, bg='#fbfdff'))
    o.append(a.arrow([(884, 194), (316, 194)], uid=uid, color='#0f4c8a', end='b'))
    o.append(a.lab(600, 212, '200 · Producto { codigo, nombre, tipo, moneda, montoMinimo, tasaAnual, estado }', size=8.6, bg='#fbfdff'))
    o.append(k.label(58, 254, '200 → el caso de uso valida las reglas y copia la instantánea   ·   404 → motivo PRODUCTO_NO_EXISTE: se guarda RECHAZADA   ·   5xx, timeout de 2 s o circuito abierto → fallback: 503 (COM-03)', size=9.0, anchor='start', color='#3d5068'))
    o.append(k.label(58, 270, 'PA-03: 2 reintentos con espera dentro de la llamada; circuit breaker con ventana de 10 llamadas, umbral 50 %, 30 s en abierto y 3 sondas en semiabierto (valores de diseño, configurables en', size=9.0, anchor='start', color='#3d5068'))
    o.append(k.label(58, 286, 'ResilienciaConfig). La ventana cuenta llamadas lógicas, no intentos; un 4xx es una respuesta y no abre el circuito. El fallback responde 503 con el id de correlación.', size=9.0, anchor='start', color='#3d5068'))

    # ---- canal 2: eventos
    o.append(a.card(36, 328, 1128, 316, 'CANAL 2 · Eventos · avisar que un producto se desactivó (COM-02)', 'PA-04 · PA-07'))
    e1, _ = a.box(58, 370, 268, 'ms-productos', None, ['GestionProductosServicio', 'desactivar() → estado INACTIVO', 'KafkaEventoPublisher.publicar'], kind='svc', port=':8081', uid=uid)
    kf, _ = a.db(508, 382, 200, 'kafka', 'topic productos.eventos', kind='broker')
    e2, _ = a.box(876, 370, 268, 'ms-solicitudes', None, ['ProductoDesactivadoListener', 'IdempotenciaStore.procesarUnaVez', 'rechazarPendientes(codigo)'], kind='svc', port=':8082', uid=uid)
    o.append(e1)
    o.append(kf)
    o.append(e2)
    o.append(a.arrow([(326, 416), (508, 416)], uid=uid, color='#a15c07', end='r'))
    o.append(a.lab(417, 407, 'publica tras el commit', size=8.6, color='#8a4a06', bg='#fbfdff'))
    o.append(a.arrow([(708, 416), (876, 416)], uid=uid, color='#a15c07', end='r'))
    o.append(a.lab(792, 407, 'entrega al consumidor', size=8.6, color='#8a4a06', bg='#fbfdff'))
    code, _ = a.code(452, 492, 300, 'ProductoDesactivado · payload JSON', PAYLOAD)
    o.append(code)
    for i, txt in enumerate(['El evento no lleva el producto entero: id,', 'código, ocurridoEn y correlationId. Con eso', 'el consumidor cierra las pendientes por código.']):
        o.append(k.label(58, 512 + i * 15, txt, size=9.2, anchor='start', color='#3d5068'))
    for i, txt in enumerate(['Una transacción: INSERT en evento_procesado +', 'UPDATE de las pendientes. Si el INSERT choca con', 'la PK, el evento ya se procesó y no se toca nada.']):
        o.append(k.label(776, 512 + i * 15, txt, size=9.2, anchor='start', color='#3d5068'))

    # ---- notas al pie
    for i, (title, lines) in enumerate(NOTES):
        n, _ = k.note(36 + i * 384, 664, 360, lines, title=title)
        o.append(n)

    o.append('</svg>')
    return '\n'.join(o)
