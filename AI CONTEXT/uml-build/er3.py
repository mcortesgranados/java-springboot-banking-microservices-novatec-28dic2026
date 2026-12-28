# -*- coding: utf-8 -*-
"""Modelo de datos 3 - relacion logica entre las dos bases (RT-02, sin FK; DIA-02)."""
import erkit as e
import svgkit as k

W = 1200
LX, LY, LW = 36, 78, 430
RX, RY, RW = 686, 78, 478
LTX, LTW = 54, 394
RTX, RTW = 704, 442

PROD = [
    ('PK', 'id', 'uuid'),
    ('UQ', 'codigo', 'varchar(20)'),
    (None, 'nombre', 'varchar(120)'),
    (None, 'moneda', 'varchar(3)'),
    (None, 'monto_minimo', 'numeric(19,2)'),
    (None, 'tasa_anual', 'numeric(5,2)'),
    (None, 'estado', 'varchar(10)'),
]

SOL = [
    ('PK', 'id', 'uuid'),
    (None, 'documento', 'varchar(20)'),
    ('LOG', 'codigo_producto', 'varchar(20)'),
    (None, 'estado', 'varchar(10)'),
    (None, 'motivo_rechazo', 'varchar(32)', True),
    (None, 'producto_nombre', 'varchar(120)', True),
    (None, 'producto_moneda', 'varchar(3)', True),
    (None, 'producto_monto_minimo', 'numeric(19,2)', True),
    (None, 'producto_tasa_anual', 'numeric(5,2)', True),
    (None, 'producto_activo', 'boolean', True),
]

EV = [
    ('PK', 'evento_id', 'uuid'),
    ('LOG', 'producto_id', 'uuid'),
    (None, 'procesado_en', 'timestamptz'),
]

NO_FK = [
    'Una FK solo existe dentro de una base. Estas dos viven en',
    'servidores distintos (RT-02), así que una FK sería una',
    'dependencia que ataría los despliegues y rompería la',
    'autonomía del servicio. La relación se mantiene con el',
    'código y con la instantánea: si el producto cambia, la',
    'solicitud sigue leyendo lo que se consultó al crearla.',
]

MENSAJE = [
    'producto_id, en evento_procesado, es otra referencia lógica: el id (UUID) del producto que traía el evento ProductoDesactivado. No se dibuja una línea hasta producto.id porque',
    'cruzaría la tabla solicitud, y ninguna consulta la necesita: el consumidor rechaza por codigo_producto, que el mensaje también trae.',
]


def build(uid='er3'):
    ptbl, ph = e.table(LTX, LY + 50, LTW, 'producto', 'MS Productos', PROD, uid=uid)
    stbl, sh = e.table(RTX, RY + 50, RTW, 'solicitud', 'MS Solicitudes', SOL, uid=uid)
    etbl, eh = e.table(RTX, RY + 50 + sh + 16, RTW, 'evento_procesado', 'MS Solicitudes', EV, uid=uid)

    lh = 50 + ph + 34
    rh = 50 + sh + 16 + eh + 34
    lbox = e.db_box(LX, LY, LW, lh, 'Base de datos · ms_productos')
    rbox = e.db_box(RX, RY, RW, rh, 'Base de datos · ms_solicitudes')

    # enlace logico: producto.codigo -> solicitud.codigo_producto
    y1 = e.row_center(LY + 50, PROD, 'codigo')
    y2 = e.row_center(RY + 50, SOL, 'codigo_producto')
    x1, x2 = LTX + LTW, RTX
    link = e.logical_link(x1, y1, x2, y2)
    gx = (x1 + x2) / 2.0
    ym = (y1 + y2) / 2.0

    l1 = 'relación lógica 1 : N'
    l2 = 'codigo_producto = producto.codigo'
    l3 = 'sin FK · sin cascada'
    lab = []
    for text, yy, size, color, bold, mono in (
        (l1, ym - 32, 11.0, '#8a4a06', True, False),
        (l2, ym - 17, 9.4, '#78350f', False, True),
        (l3, ym + 25, 9.2, '#8a4a06', False, False),
    ):
        wtx = (e.mw(text, size) if mono else k.tw(text, size, bold)) + 14
        lab.append(f'<rect x="{gx - wtx / 2:.1f}" y="{yy - size - 1.5:.1f}" width="{wtx:.1f}" height="{size + 6.5:.1f}" rx="4" fill="#ffffff"/>')
        lab.append(k.label(gx, yy, text, size=size, color=color, bold=bold, mono=mono))

    # notas bajo la columna izquierda
    ny = LY + lh + 18
    nfk, nfh = k.note(LX, ny, LW, NO_FK, title='Por qué no hay claves foráneas')
    leg = e.legend(LX, ny + nfh + 12, LW, [
        ('link', 'relación lógica: la base no la impone'),
        ('crow', 'lado «muchos»: un producto, muchas solicitudes'),
        ('pk', 'clave primaria de la tabla'),
        ('log', 'referencia lógica: apunta a la otra base'),
    ])
    leg_h = 26 + 4 * 21 + 6

    by = max(RY + rh + 18, ny + nfh + 12 + leg_h + 16)
    mns, mnh = k.note(LX, by, 1120, MENSAJE, title='El evento no es una relación, es un mensaje')
    H = int(by + mnh + 24)

    out = [k.svg_open(W, H, uid, 'Relacion logica entre la base de datos de productos y la de solicitudes: una por microservicio, sin claves foraneas'), k.defs(uid)]
    out.append(f'<rect x="0" y="0" width="{W}" height="{H}" fill="#ffffff"/>')
    out.append(k.label(40, 32, 'Relación entre las dos bases: una por microservicio (RT-02)', size=11.0, color='#0f4c8a', anchor='start', bold=True))
    out.append(k.label(40, 50, 'No hay claves foráneas entre servicios. La relación es lógica: el código del producto en la solicitud y la instantánea que esta guarda.', size=9.6, anchor='start'))
    out.append(lbox)
    out.append(rbox)
    out.append(ptbl)
    out.append(stbl)
    out.append(etbl)
    out.append(f'<text x="{LTX}" y="{LY + lh - 13:.1f}" font-size="9.4" fill="#6b7f95">Columnas completas en la figura 1.</text>')
    out.append(f'<text x="{RTX}" y="{RY + rh - 13:.1f}" font-size="9.4" fill="#6b7f95">Columnas completas en la figura 2.</text>')
    out.append(link)
    out.extend(lab)
    out.append(nfk)
    out.append(leg)
    out.append(mns)
    out.append('</svg>')
    return '\n'.join(out)
