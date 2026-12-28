# -*- coding: utf-8 -*-
"""Modelo de datos 1 - tabla producto del MS Productos (DIA-02, RT-02, RN-01..RN-03)."""
import erkit as e
import svgkit as k

W = 1200
TX, TY, TW = 52, 78, 492
NX, NW = 574, 566

COLS = [
    ('--', 'IDENTIDAD'),
    ('PK', 'id', 'uuid'),
    ('UQ', 'codigo', 'varchar(20)'),
    ('--', 'DATOS DEL PRODUCTO'),
    (None, 'nombre', 'varchar(120)'),
    (None, 'tipo', 'varchar(20)'),
    (None, 'descripcion', 'varchar(500)'),
    (None, 'tasa_anual', 'numeric(5,2)'),
    (None, 'monto_minimo', 'numeric(19,2)'),
    (None, 'moneda', 'varchar(3)'),
    ('--', 'ESTADO, AUDITORÍA Y BLOQUEO'),
    (None, 'estado', 'varchar(10)'),
    (None, 'creado_en', 'timestamptz'),
    (None, 'actualizado_en', 'timestamptz'),
    (None, 'version', 'bigint'),
]

IDX = [
    ('PK', 'producto_pkey', '(id)'),
    ('UQ', 'uq_producto_codigo', '(codigo)'),
    ('CK', 'ck_producto_tasa', 'tasa_anual BETWEEN 0 AND 100'),
    ('CK', 'ck_producto_monto', 'monto_minimo >= 0'),
    ('CK', 'ck_producto_usd', ["moneda <> 'USD' OR", "tipo IN ('CUENTA_AHORROS','CDT')"]),
    ('CK', 'ck_producto_tipo', ["tipo IN ('CUENTA_AHORROS','CUENTA_CORRIENTE','CDT',", "'TARJETA_CREDITO','CREDITO_CONSUMO')"]),
    ('CK', 'ck_producto_moneda', "moneda IN ('COP','USD')"),
    ('CK', 'ck_producto_estado', "estado IN ('ACTIVO','INACTIVO')"),
]

NOTES = [
    ('RN-01 · código único e inmutable', [
        'uq_producto_codigo es la última línea de defensa: si dos',
        'altas con el mismo código llegan a la vez, la segunda choca',
        'contra el índice y el handler responde 409. actualizar() no',
        'toca la columna codigo: el código no cambia nunca.',
    ]),
    ('RN-02 · RN-03 · la regla también en la base', [
        'La tasa (de 0 a 100) y el monto (no negativo) se validan en',
        'el dominio y se repiten como CHECK. El CHECK no da el',
        'mensaje: impide que una migración o un script dejen una fila',
        'que el dominio nunca habría aceptado. Si la moneda es USD,',
        "el tipo solo puede ser CUENTA_AHORROS o CDT: ck_producto_usd.",
    ]),
    ('Auditoría y bloqueo optimista', [
        'creado_en y actualizado_en son timestamptz: un instante en',
        'UTC, el mismo que maneja Java con Instant.',
        'version es el @Version de JPA: cada UPDATE compara la versión',
        'y la incrementa. Dos administradores no se pisan: el que',
        'llega tarde recibe 409 (PRD-04).',
    ]),
    ('¿Por qué no hay más índices?', [
        'PRD-03 lista con filtros por tipo, estado y rango de tasa. Ese',
        'listado se sirve de la caché (PA-02) y el catálogo son decenas',
        'de filas: recorrer la tabla es más barato que otro índice. Si',
        'creciera, el primer candidato sería (estado, tipo, tasa_anual).',
        'La búsqueda por código ya la cubre uq_producto_codigo (RN-06).',
    ]),
]


def build(uid='er1'):
    tbl, th = e.table(TX, TY, TW, 'producto', 'MS Productos', COLS, IDX, uid=uid)

    nsvg = []
    ny = TY
    for title, lines in NOTES:
        s, nh = k.note(NX, ny, NW, lines, title=title)
        nsvg.append(s)
        ny += nh + 12

    H = int(max(TY + th + 26, ny + 14))
    out = [k.svg_open(W, H, uid, 'Tabla producto del microservicio de productos: columnas, tipos, clave primaria, unica y restricciones'), k.defs(uid)]
    out.append(f'<rect x="0" y="0" width="{W}" height="{H}" fill="#ffffff"/>')
    out.append(k.label(40, 32, 'MS Productos · tabla producto', size=11.0, color='#0f4c8a', anchor='start', bold=True))
    out.append(k.label(40, 50, 'El catálogo en una sola tabla: el código es único e inmutable y el estado decide si el producto se puede editar o vender.', size=9.6, anchor='start'))
    out.append(tbl)
    out.extend(nsvg)
    out.append('</svg>')
    return '\n'.join(out)
