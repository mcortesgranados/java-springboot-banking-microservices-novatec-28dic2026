# -*- coding: utf-8 -*-
"""Secuencia 1 - crear solicitud: camino con exito (DIA-03)."""
import sdkit as s
import svgkit as k

W, H = 1230, 842
XS = [82, 234, 386, 538, 690, 842, 994, 1146]
HW = 144
HY, HH = 60, 46
TOP = HY + HH
BOT = 724


def build(uid='sd1'):
    out = [k.svg_open(W, H, uid, 'Diagrama de secuencia: creacion de una solicitud con exito'), s.defs(uid)]
    out.append(f'<rect x="0" y="0" width="{W}" height="{H}" fill="#ffffff"/>')
    out.append(k.label(40, 32, 'MS Solicitudes · crear solicitud (DIA-03): camino con éxito', size=11.0, color='#0f4c8a', anchor='start', bold=True))
    out.append(k.label(40, 50, 'SOL-01 y COM-01: se valida contra el catálogo por REST, en orden, y la solicitud se guarda PENDIENTE.', size=9.6, anchor='start'))

    parts = [
        (('SolicitudForm', 'Component'), 'Angular · PA-11', 'adapter'),
        ('RutasGateway', 'API Gateway · PA-05', 'infra'),
        ('SolicitudController', 'MS Solicitudes · REST', 'adapter'),
        (('GestionSolicitudes', 'Servicio'), 'caso de uso', 'service'),
        ('SolicitudJpaAdapter', 'BD solicitudes · JPA', 'adapter'),
        ('ProductoClienteRest', 'adaptador REST · PA-03', 'adapter'),
        ('ProductoController', 'MS Productos · REST', 'adapter'),
        ('ProductoJpaAdapter', 'BD productos · JPA', 'adapter'),
    ]
    for cx, (name, stereo, kind) in zip(XS, parts):
        out.append(s.participant(cx, HY, HW, name, stereo, kind, uid=uid, h=HH))
    for cx in XS:
        out.append(s.lifeline(cx, TOP, BOT))

    # barras de activacion
    out.append(s.act(XS[2], 204, 462))
    out.append(s.act(XS[3], 202, 424))
    out.append(s.act(XS[4], 232, 44))
    out.append(s.act(XS[4], 562, 44))
    out.append(s.act(XS[5], 292, 162))
    out.append(s.act(XS[6], 324, 102))
    out.append(s.act(XS[7], 352, 44))

    # mensajes
    out.append(s.msg(XS[0], XS[1], 148, 'POST /api/solicitudes', num=1, uid=uid))
    out.append(s.msg(XS[1], XS[2], 178, 'enruta a ms-solicitudes', num=2, uid=uid))
    out.append(s.msg(XS[2], XS[3], 208, 'crear(cmd)', num=3, uid=uid))
    out.append(s.msg(XS[3], XS[4], 240, 'existePendiente(doc, codigo)', num=4, uid=uid))
    out.append(s.msg(XS[4], XS[3], 268, 'false', kind='ret', uid=uid))
    out.append(s.msg(XS[3], XS[5], 300, 'obtenerProducto(codigo)', num=5, uid=uid))
    out.append(s.msg(XS[5], XS[6], 330, 'GET /api/productos/{codigo}', num=6, uid=uid))
    out.append(s.msg(XS[6], XS[7], 360, 'buscar(codigo)', num=7, uid=uid))
    out.append(s.msg(XS[7], XS[6], 388, 'Optional<Producto>', kind='ret', uid=uid))
    out.append(s.msg(XS[6], XS[5], 416, '200 {activo: true, ...}', kind='ret', uid=uid))
    out.append(s.msg(XS[5], XS[3], 444, 'Producto', kind='ret', uid=uid))
    out.append(s.selfmsg(XS[3], 466, 'validar(producto, monto, moneda) → vacío', num=8, uid=uid, limit=W - 20))
    out.append(s.selfmsg(XS[3], 514, 'crear(datos, producto): nace PENDIENTE', num=9, uid=uid, limit=W - 20))
    out.append(s.msg(XS[3], XS[4], 570, 'guardar(solicitud)', num=10, uid=uid))
    out.append(s.msg(XS[4], XS[3], 598, 'solicitud guardada', kind='ret', uid=uid))
    out.append(s.msg(XS[3], XS[2], 632, '201 Created', kind='ret', uid=uid))
    out.append(s.msg(XS[2], XS[1], 660, '201', kind='ret', uid=uid))
    out.append(s.msg(XS[1], XS[0], 688, '201 {id, estado: PENDIENTE}', kind='ret', uid=uid))

    # notas
    n1, _ = k.note(24, 744, 392, [
        'existePendiente(doc, codigo) se comprueba antes de',
        'llamar al catálogo. Si ya hay una PENDIENTE del mismo',
        'documento y producto: 409 sin crear registro (diagrama 2).',
    ], title='RN-05 · duplicados')
    out.append(n1)
    n2, _ = k.note(432, 744, 400, [
        'Entre ProductoController y ProductoJpaAdapter está',
        'GestionProductosServicio: @Cacheable("productos") evita',
        'ir a la base si la consulta ya está en caché (TTL 10 min).',
    ], title='PA-02 · caché en productos')
    out.append(n2)
    n3, _ = k.note(848, 744, 358, [
        'AuthInterceptor añade Bearer y X-Correlation-Id;',
        'el gateway lo propaga y viaja en la cabecera a',
        'productos: un mismo id en los logs de ambos servicios.',
    ], title='PA-07 · correlación')
    out.append(n3)

    out.append('</svg>')
    return '\n'.join(out)
