# -*- coding: utf-8 -*-
"""Secuencia 4 - evento ProductoDesactivado: consumo idempotente (COM-02, PA-04)."""
import sdkit as s
import svgkit as k

W, H = 1210, 990
XS = [86, 258, 430, 602, 774, 946, 1118]
HW = 156
HY, HH = 90, 46
TOP = HY + HH
BOT = 854
FX, FW = 40, 1130


def build(uid='sd4'):
    out = [k.svg_open(W, H, uid, 'Diagrama de secuencia: evento de producto desactivado con consumo idempotente'), s.defs(uid)]
    out.append(f'<rect x="0" y="0" width="{W}" height="{H}" fill="#ffffff"/>')
    out.append(k.label(40, 30, 'Evento ProductoDesactivado: publicar tras el commit, consumir una sola vez', size=11.0, color='#0f4c8a', anchor='start', bold=True))
    out.append(k.label(40, 48, 'COM-02 y PA-04: el evento sale cuando la transacción ya confirmó; el consumidor lo procesa una vez y en su propia transacción.', size=9.6, anchor='start'))

    parts = [
        ('ProductoController', 'MS Productos · REST', 'adapter'),
        (('GestionProductos', 'Servicio'), 'caso de uso', 'service'),
        ('KafkaEventoPublisher', 'Kafka · productos.eventos', 'adapter'),
        (('ProductoDesactivado', 'Listener'), 'MS Solicitudes · evento', 'adapter'),
        (('GestionSolicitudes', 'Servicio'), 'caso de uso', 'service'),
        ('IdempotenciaStore', 'idempotencia · PA-04', 'infra'),
        ('SolicitudJpaAdapter', 'BD solicitudes · JPA', 'adapter'),
    ]
    for cx, (name, stereo, kind) in zip(XS, parts):
        out.append(s.participant(cx, HY, HW, name, stereo, kind, uid=uid, h=HH))
    for cx in XS:
        out.append(s.lifeline(cx, TOP, BOT))

    # barras
    out.append(s.act(XS[0], 164, 20))
    out.append(s.act(XS[1], 162, 168))
    out.append(s.act(XS[2], 312, 90))
    out.append(s.act(XS[3], 388, 302))
    out.append(s.act(XS[3], 730, 102))
    out.append(s.act(XS[4], 420, 244))
    out.append(s.act(XS[4], 730, 70))
    out.append(s.act(XS[5], 482, 156))
    out.append(s.act(XS[5], 730, 42))
    out.append(s.act(XS[6], 560, 44))

    # parte A
    out.append(s.band(40, 58, FW, 'A · MS Productos: desactivar, vaciar la caché y publicar después del commit'))
    out.append(s.msg(XS[0], XS[1], 170, 'desactivar(codigo)', num=1, uid=uid))
    out.append(s.selfmsg(XS[1], 194, 'Producto.desactivar() → INACTIVO', num=2, uid=uid, limit=W - 20))
    out.append(s.selfmsg(XS[1], 240, 'guardar() · @CacheEvict(allEntries = true)', num=3, uid=uid, limit=W - 20))
    out.append(s.mark(XS[1], 292, 'commit de la transacción', limit=W - 20))
    out.append(s.msg(XS[1], XS[2], 320, 'publicar(evento)', num=4, uid=uid))

    # parte B
    out.append(s.band(40, 344, FW, 'B · MS Solicitudes: recibir el evento y rechazar las pendientes una sola vez'))
    out.append(s.msg(XS[2], XS[3], 396, 'evento · topic productos.eventos', num=5, uid=uid))
    out.append(s.msg(XS[3], XS[4], 426, 'rechazarPendientes(codigo, eventoId)', num=6, uid=uid))

    out.append(s.frame(FX, 448, FW, 392, 'alt', '[primera entrega · el eventoId no está en evento_procesado]'))
    out.append(s.msg(XS[4], XS[5], 490, 'procesarUnaVez(eventoId, accion)', num=7, uid=uid))
    out.append(s.selfmsg(XS[5], 512, 'INSERT evento_procesado (PK eventoId)', num=8, uid=uid, limit=W - 20, side='left'))
    out.append(s.msg(XS[5], XS[6], 568, 'accion: rechazarPendientes(codigo)', num=9, uid=uid))
    out.append(s.msg(XS[6], XS[5], 596, '3', kind='ret', uid=uid))
    out.append(s.msg(XS[5], XS[4], 624, 'true', kind='ret', uid=uid))
    out.append(s.msg(XS[4], XS[3], 652, '3', kind='ret', uid=uid))
    out.append(s.mark(XS[3], 678, 'commit + ack del mensaje', limit=W - 20))

    out.append(s.else_bar(FX, 696, FW, '[reenvío del broker · el eventoId ya existe en evento_procesado]'))
    out.append(s.msg(XS[4], XS[5], 738, 'procesarUnaVez(eventoId, accion)', num=10, uid=uid))
    out.append(s.msg(XS[5], XS[4], 766, 'false', kind='ret', uid=uid))
    out.append(s.msg(XS[4], XS[3], 794, '0', kind='ret', uid=uid))
    out.append(s.mark(XS[3], 820, 'ack sin cambios', limit=W - 20))

    # notas
    n1, _ = k.note(24, 874, 392, [
        'publicar(evento) ocurre después del commit. Lleva id',
        '(UUID), codigoProducto, ocurridoEn y correlationId;',
        'no lleva el agregado entero. Si el envío falla, se',
        'reintenta: el consumidor tolera duplicados.',
    ], title='COM-02 · el evento')
    out.append(n1)
    n2, _ = k.note(432, 874, 400, [
        'El eventoId es la clave primaria de evento_procesado:',
        'si el INSERT choca, el mensaje ya se procesó. No hay',
        'consulta previa ni ventana de carrera entre comprobar',
        'e insertar: la base de datos decide.',
    ], title='PA-04 · idempotencia por clave primaria')
    out.append(n2)
    n3, _ = k.note(846, 874, 346, [
        'El INSERT del eventoId, el UPDATE de las pendientes y',
        'el ack se confirman juntos. Si algo falla, no queda',
        'marcado como procesado y el broker puede reenviarlo.',
        'Solo toca estado = PENDIENTE: lo ya cerrado no cambia.',
    ], title='misma transacción')
    out.append(n3)

    out.append('</svg>')
    return '\n'.join(out)
