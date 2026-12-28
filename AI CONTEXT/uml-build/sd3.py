# -*- coding: utf-8 -*-
"""Secuencia 3 - aprobar una solicitud (SOL-02)."""
import sdkit as s
import svgkit as k

W, H = 1210, 1300
XS = [86, 258, 430, 602, 774, 946, 1118]
HW = 156
HY, HH = 58, 46
TOP = HY + HH
BOT = 1168
FX, FW = 40, 1130


def build(uid='sd3'):
    out = [k.svg_open(W, H, uid, 'Diagrama de secuencia: aprobacion de una solicitud pendiente'), s.defs(uid)]
    out.append(f'<rect x="0" y="0" width="{W}" height="{H}" fill="#ffffff"/>')
    out.append(k.label(40, 30, 'MS Solicitudes · aprobar una solicitud (SOL-02)', size=11.0, color='#0f4c8a', anchor='start', bold=True))
    out.append(k.label(40, 48, 'El asesor aprueba: primero se exige el estado PENDIENTE y después se revalida el catálogo antes de tocar la solicitud.', size=9.6, anchor='start'))

    parts = [
        ('SolicitudService', 'Angular · rol ASESOR', 'adapter'),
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
    out.append(s.act(XS[2], 192, 470))
    out.append(s.act(XS[3], 190, 444))
    out.append(s.act(XS[4], 220, 44))
    out.append(s.act(XS[4], 560, 44))
    out.append(s.act(XS[5], 354, 96))
    out.append(s.act(XS[6], 382, 44))
    out.append(s.act(XS[3], 738, 52))
    out.append(s.act(XS[5], 910, 154))
    out.append(s.act(XS[6], 936, 44))

    # camino con exito
    out.append(s.msg(XS[0], XS[1], 138, 'POST /api/solicitudes/{id}/aprobacion', num=1, uid=uid))
    out.append(s.msg(XS[1], XS[2], 168, 'enruta · rol ASESOR (si no, 403)', num=2, uid=uid))
    out.append(s.msg(XS[2], XS[3], 198, 'aprobar(id, asesor)', num=3, uid=uid))
    out.append(s.msg(XS[3], XS[4], 228, 'buscarPorId(id)', num=4, uid=uid))
    out.append(s.msg(XS[4], XS[3], 256, 'Solicitud', kind='ret', uid=uid))
    out.append(s.selfmsg(XS[3], 306, 'exigirEstadoPendiente() · si no, 409', num=5, uid=uid, limit=W - 20))
    out.append(s.msg(XS[3], XS[5], 362, 'obtenerProducto(codigo)', num=6, uid=uid))
    out.append(s.msg(XS[5], XS[6], 390, 'GET /api/productos/{codigo}', num=7, uid=uid))
    out.append(s.msg(XS[6], XS[5], 416, '200 {activo: true, ...}', kind='ret', uid=uid))
    out.append(s.msg(XS[5], XS[3], 442, 'Producto', kind='ret', uid=uid))
    out.append(s.selfmsg(XS[3], 464, 'validar(producto, monto, moneda) → vacío', num=8, uid=uid, limit=W - 20))
    out.append(s.selfmsg(XS[3], 512, 'aprobar(asesor): PENDIENTE → APROBADA', num=9, uid=uid, limit=W - 20))
    out.append(s.msg(XS[3], XS[4], 568, 'guardar(solicitud)', num=10, uid=uid))
    out.append(s.msg(XS[4], XS[3], 596, 'solicitud guardada', kind='ret', uid=uid))
    out.append(s.msg(XS[3], XS[2], 626, '200 OK', kind='ret', uid=uid))
    out.append(s.msg(XS[2], XS[1], 654, '200', kind='ret', uid=uid))
    out.append(s.msg(XS[1], XS[0], 680, '200 {id, estado: APROBADA}', kind='ret', uid=uid))

    # alternativas
    out.append(s.frame(FX, 706, FW, 448, 'alt', '[D · la solicitud ya está APROBADA o RECHAZADA]'))
    out.append(s.selfmsg(XS[3], 746, 'exigirEstadoPendiente() → excepción', num=11, uid=uid, limit=W - 20))
    out.append(s.msg(XS[3], XS[2], 798, '409 Conflict · sin tocar nada', kind='ret', uid=uid))
    out.append(s.msg(XS[2], XS[1], 824, '409', kind='ret', uid=uid))
    out.append(s.msg(XS[1], XS[0], 850, '409 Conflict {mensaje}', kind='ret', uid=uid))

    out.append(s.else_bar(FX, 866, FW, '[E · el catálogo no responde o el circuito está abierto]'))
    out.append(s.msg(XS[3], XS[5], 918, 'obtenerProducto(codigo)', num=12, uid=uid))
    out.append(s.msg(XS[5], XS[6], 944, 'GET /api/productos/{codigo}', num=13, uid=uid))
    out.append(s.selfmsg(XS[5], 964, 'timeout · reintentos · circuito abierto', num=14, uid=uid, limit=W - 20, side='left'))
    out.append(s.selfmsg(XS[5], 1006, 'fallback(codigo, ex)', num=15, uid=uid, limit=W - 20, side='left'))
    out.append(s.msg(XS[5], XS[3], 1056, '503', kind='ret', uid=uid))
    out.append(s.msg(XS[3], XS[2], 1082, '503 {mensaje, correlationId}', kind='ret', uid=uid))
    out.append(s.msg(XS[2], XS[1], 1108, '503', kind='ret', uid=uid))
    out.append(s.msg(XS[1], XS[0], 1134, '503 {mensaje claro, correlationId}', kind='ret', uid=uid))

    # notas
    n1, _ = k.note(24, 1188, 392, [
        'exigirEstadoPendiente() es la primera comprobación',
        'de aprobar() y de rechazar(). Si la solicitud ya está',
        'APROBADA o RECHAZADA, se responde 409 y no se',
        'escribe nada: los estados finales no tienen salida.',
    ], title='SOL-02 · solo lo pendiente')
    out.append(n1)
    n2, _ = k.note(432, 1188, 392, [
        'Entre la creación y la aprobación el producto pudo',
        'desactivarse, o el evento de COM-02 pudo llegar tarde.',
        'Aprobar vuelve a ejecutar validar() contra el catálogo',
        'actual antes de tocar el estado de la solicitud.',
    ], title='por qué se revalida el catálogo')
    out.append(n2)
    n3, _ = k.note(840, 1188, 346, [
        'Si validar() devuelve un motivo (por ejemplo',
        'PRODUCTO_INACTIVO), la aprobación no se ejecuta: la',
        'solicitud pasa a RECHAZADA con ese motivo, igual que',
        'en el caso B del diagrama 2.',
    ], title='si al revalidar ya no cumple')
    out.append(n3)

    out.append('</svg>')
    return '\n'.join(out)
