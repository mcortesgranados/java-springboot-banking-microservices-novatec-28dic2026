# -*- coding: utf-8 -*-
"""Modelo de datos 2 - tablas solicitud y evento_procesado del MS Solicitudes (DIA-02, RN-05, PA-04)."""
import erkit as e
import svgkit as k

W = 1200
SX, SY, SW = 44, 78, 540
EX, EY, EW = 606, 78, 352
NX, NW = 606, 566

SOL_COLS = [
    ('--', 'IDENTIDAD Y DATOS'),
    ('PK', 'id', 'uuid'),
    (None, 'documento', 'varchar(20)'),
    ('LOG', 'codigo_producto', 'varchar(20)'),
    (None, 'monto_inicial', 'numeric(19,2)'),
    (None, 'moneda', 'varchar(3)'),
    ('--', 'ESTADO'),
    (None, 'estado', 'varchar(10)'),
    (None, 'motivo_rechazo', 'varchar(32)', True),
    ('--', 'INSTANTÁNEA · ProductoConsultado'),
    (None, 'producto_nombre', 'varchar(120)', True),
    (None, 'producto_moneda', 'varchar(3)', True),
    (None, 'producto_monto_minimo', 'numeric(19,2)', True),
    (None, 'producto_tasa_anual', 'numeric(5,2)', True),
    (None, 'producto_activo', 'boolean', True),
    ('--', 'AUDITORÍA Y BLOQUEO'),
    (None, 'creado_en', 'timestamptz'),
    (None, 'actualizado_en', 'timestamptz'),
    (None, 'version', 'bigint'),
]

SOL_IDX = [
    ('PK', 'solicitud_pkey', '(id)'),
    ('UX', 'ux_solicitud_pendiente', ["(documento, codigo_producto)", "WHERE estado = 'PENDIENTE'"]),
    ('IX', 'ix_solicitud_documento', '(documento, creado_en DESC)'),
    ('IX', 'ix_solicitud_producto', ["(codigo_producto)", "WHERE estado = 'PENDIENTE'"]),
    ('CK', 'ck_solicitud_motivo', ["(estado = 'RECHAZADA') =", '(motivo_rechazo IS NOT NULL)']),
    ('CK', 'ck_solicitud_instantanea', ["num_nonnulls(producto_nombre, producto_moneda,", "producto_monto_minimo, producto_tasa_anual, producto_activo) IN (0,5)"]),
    ('CK', 'ck_solicitud_sin_producto', ["(producto_nombre IS NULL) = (motivo_rechazo", "IS NOT DISTINCT FROM 'PRODUCTO_NO_EXISTE')"]),
    ('CK', 'ck_solicitud_estado', "estado IN ('PENDIENTE','APROBADA','RECHAZADA')"),
    ('CK', 'ck_solicitud_moneda', "moneda IN ('COP','USD')"),
]

EV_COLS = [
    ('PK', 'evento_id', 'uuid'),
    ('LOG', 'producto_id', 'uuid'),
    (None, 'procesado_en', 'timestamptz'),
]

EV_IDX = [
    ('PK', 'evento_procesado_pkey', '(evento_id)'),
]

NOTES = [
    ('RN-05 · índice único parcial', [
        'ux_solicitud_pendiente es UNIQUE sobre (documento, codigo_producto)',
        "solo para las filas con estado = 'PENDIENTE'. Un cliente puede tener",
        'muchas solicitudes del mismo producto, pero solo una pendiente a la',
        'vez; las APROBADA y RECHAZADA quedan fuera del índice. La sección de',
        'RN-05 lo recorre con filas de ejemplo.',
    ]),
    ('Las cerradas no ocupan el cupo', [
        'El WHERE es lo que separa RN-05 de un UNIQUE a secas: el mismo cliente',
        'puede volver a solicitar el producto después de un rechazo o de una',
        'aprobación, y ese caso legítimo no choca. Solo bloquea la segunda',
        'PENDIENTE del mismo documento y producto.',
    ]),
    ('La instantánea, columna a columna', [
        'producto_* copia lo que el catálogo respondió al crear o al revalidar:',
        'nombre, moneda, monto mínimo, tasa y si estaba activo. Es un @Embedded',
        'de ProductoConsultado, no una relación: si el producto cambia después,',
        'la solicitud no se mueve. Las cinco van juntas y son NULL en un solo',
        'caso: motivo PRODUCTO_NO_EXISTE, cuando no hubo nada que copiar. El',
        'codigo del snapshot es codigo_producto: no se guarda dos veces.',
    ]),
    ('evento_procesado · PA-04', [
        'Tres columnas: el id del evento (PK), el id del producto que traía el',
        'mensaje y el instante en que se procesó. El INSERT va en la misma',
        'transacción que el UPDATE de las pendientes: o quedan las dos cosas,',
        'o no queda ninguna.',
    ]),
]


def build(uid='er2'):
    sol, sh = e.table(SX, SY, SW, 'solicitud', 'MS Solicitudes', SOL_COLS, SOL_IDX, uid=uid)
    ev, eh = e.table(EX, EY, EW, 'evento_procesado', 'MS Solicitudes', EV_COLS, EV_IDX, uid=uid)

    nsvg = []
    ny = EY + eh + 14
    for title, lines in NOTES:
        s, nh = k.note(NX, ny, NW, lines, title=title)
        nsvg.append(s)
        ny += nh + 12

    H = int(max(SY + sh + 26, ny + 14))
    out = [k.svg_open(W, H, uid, 'Tablas solicitud y evento_procesado del microservicio de solicitudes: columnas, tipos, indices y restricciones'), k.defs(uid)]
    out.append(f'<rect x="0" y="0" width="{W}" height="{H}" fill="#ffffff"/>')
    out.append(k.label(40, 32, 'MS Solicitudes · tablas solicitud y evento_procesado', size=11.0, color='#0f4c8a', anchor='start', bold=True))
    out.append(k.label(40, 50, 'Una fila por solicitud, con la instantánea del producto consultado; una fila por evento consumido, para no procesarlo dos veces.', size=9.6, anchor='start'))
    out.append(sol)
    out.append(ev)
    out.extend(nsvg)
    out.append('</svg>')
    return '\n'.join(out)
