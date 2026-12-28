# -*- coding: utf-8 -*-
"""Secuencia 2 - crear solicitud: errores (DIA-03)."""
import sdkit as s
import svgkit as k

W, H = 1210, 1225
XS = [86, 258, 430, 602, 774, 946, 1118]
HW = 156
HY, HH = 58, 46
TOP = HY + HH
BOT = 1092
FX, FW = 40, 1130


def build(uid='sd2'):
    out = [k.svg_open(W, H, uid, 'Diagrama de secuencia: errores al crear una solicitud'), s.defs(uid)]
    out.append(f'<rect x="0" y="0" width="{W}" height="{H}" fill="#ffffff"/>')
    out.append(k.label(40, 30, 'MS Solicitudes · crear solicitud: los tres errores (DIA-03)', size=11.0, color='#0f4c8a', anchor='start', bold=True))
    out.append(k.label(40, 48, 'Desenlaces alternativos al paso 3. Solo el caso B guarda la solicitud; en A y en C no se crea nada.', size=9.6, anchor='start'))

    parts = [
        (('SolicitudForm', 'Component'), 'Angular · PA-11', 'adapter'),
        ('RutasGateway', 'API Gateway · PA-05', 'infra'),
        ('SolicitudController', 'MS Solicitudes · REST', 'adapter'),
        (('GestionSolicitudes', 'Servicio'), 'caso de uso', 'service'),
        ('SolicitudJpaAdapter', 'BD solicitudes · JPA', 'adapter'),
        ('ProductoClienteRest', 'adaptador REST · PA-03', 'adapter'),
        ('ProductoController', 'MS Productos · REST', 'adapter'),
    ]
    for cx, (name, stereo, kind) in zip(XS, parts):
        out.append(s.participant(cx, HY, HW, name, stereo, kind, uid=uid, h=HH))
    for cx in XS:
        out.append(s.lifeline(cx, TOP, BOT))

    # barras
    out.append(s.act(XS[2], 194, 872))
    out.append(s.act(XS[3], 192, 820))
    out.append(s.act(XS[4], 254, 44))
    out.append(s.act(XS[4], 648, 44))
    out.append(s.act(XS[5], 440, 96))
    out.append(s.act(XS[5], 834, 156))
    out.append(s.act(XS[6], 468, 44))

    # prefijo comun
    out.append(s.msg(XS[0], XS[1], 140, 'POST /api/solicitudes', num=1, uid=uid))
    out.append(s.msg(XS[1], XS[2], 170, 'enruta a ms-solicitudes', num=2, uid=uid))
    out.append(s.msg(XS[2], XS[3], 200, 'crear(cmd)', num=3, uid=uid))

    # marco alt con tres operandos
    out.append(s.frame(FX, 222, FW, 856, 'alt', '[A · RN-05: ya existe una PENDIENTE del mismo documento y producto]'))
    out.append(s.msg(XS[3], XS[4], 262, 'existePendiente(doc, codigo)', num=4, uid=uid))
    out.append(s.msg(XS[4], XS[3], 290, 'true', kind='ret', uid=uid))
    out.append(s.msg(XS[3], XS[2], 318, '409 · sin crear registro', kind='ret', uid=uid))
    out.append(s.msg(XS[2], XS[1], 346, '409', kind='ret', uid=uid))
    out.append(s.msg(XS[1], XS[0], 374, '409 Conflict {codigo, mensaje}', kind='ret', uid=uid))

    out.append(s.else_bar(FX, 394, FW, '[B · el catálogo responde y la validación falla]'))
    out.append(s.msg(XS[3], XS[5], 448, 'obtenerProducto(codigo)', num=5, uid=uid))
    out.append(s.msg(XS[5], XS[6], 476, 'GET /api/productos/{codigo}', num=6, uid=uid))
    out.append(s.msg(XS[6], XS[5], 504, '200 {moneda: USD, activo: true}', kind='ret', uid=uid))
    out.append(s.msg(XS[5], XS[3], 530, 'Producto', kind='ret', uid=uid))
    out.append(s.selfmsg(XS[3], 552, 'validar(producto, monto, moneda) → MONEDA_NO_COINCIDE', num=7, uid=uid, limit=W - 20))
    out.append(s.selfmsg(XS[3], 600, 'crear(datos, producto) → rechazar(motivo)', num=8, uid=uid, limit=W - 20))
    out.append(s.msg(XS[3], XS[4], 656, 'guardar(solicitud RECHAZADA)', num=9, uid=uid))
    out.append(s.msg(XS[4], XS[3], 684, 'solicitud guardada', kind='ret', uid=uid))
    out.append(s.msg(XS[3], XS[2], 712, '201 Created', kind='ret', uid=uid))
    out.append(s.msg(XS[2], XS[1], 738, '201', kind='ret', uid=uid))
    out.append(s.msg(XS[1], XS[0], 764, '201 {estado: RECHAZADA, motivoRechazo}', kind='ret', uid=uid))

    out.append(s.else_bar(FX, 786, FW, '[C · el catálogo no responde: timeout, reintentos agotados o circuito abierto]'))
    out.append(s.msg(XS[3], XS[5], 842, 'obtenerProducto(codigo)', num=10, uid=uid))
    out.append(s.msg(XS[5], XS[6], 870, 'GET /api/productos/{codigo}', num=11, uid=uid))
    out.append(s.selfmsg(XS[5], 890, 'timeout 2 s · reintento 1 · reintento 2', num=12, uid=uid, limit=W - 20, side='left'))
    out.append(s.selfmsg(XS[5], 932, 'fallback(codigo, ex)', num=13, uid=uid, limit=W - 20, side='left'))
    out.append(s.msg(XS[5], XS[3], 980, '503 Service Unavailable', kind='ret', uid=uid))
    out.append(s.msg(XS[3], XS[2], 1006, '503 {mensaje, correlationId}', kind='ret', uid=uid))
    out.append(s.msg(XS[2], XS[1], 1032, '503', kind='ret', uid=uid))
    out.append(s.msg(XS[1], XS[0], 1058, '503 {mensaje claro, correlationId}', kind='ret', uid=uid))

    # notas
    n1, _ = k.note(24, 1112, 392, [
        'validar() devuelve el primero en orden estable:',
        'PRODUCTO_NO_EXISTE (404 del catálogo), PRODUCTO_INACTIVO,',
        'MONEDA_NO_COINCIDE y MONTO_INSUFICIENTE. Con cualquier',
        'motivo la solicitud se guarda RECHAZADA y responde 201.',
    ], title='B · los cuatro motivos (SOL-01)')
    out.append(n1)
    n2, _ = k.note(432, 1112, 400, [
        'ProductoClienteRest aplica un timeout de 2 s, dos',
        'reintentos con espera y un circuit breaker. Si el',
        'circuito ya está abierto no se intenta: se va directo',
        'al fallback, que responde 503 sin escribir nada.',
    ], title='C · resiliencia de la llamada (PA-03)')
    out.append(n2)
    n3, _ = k.note(846, 1112, 350, [
        'El fallback no deja nada a medias: no hay solicitud',
        'guardada ni cambio de estado. El 503 lleva un mensaje',
        'claro y el X-Correlation-Id para rastrear el fallo.',
        'La misma regla aplica al aprobar (diagrama 3).',
    ], title='COM-03 · ni se pierde ni se aprueba')
    out.append(n3)

    out.append('</svg>')
    return '\n'.join(out)
