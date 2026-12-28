# -*- coding: utf-8 -*-
"""Diagrama 2 — MS Productos: «include» y «extend»."""
import svgkit as k
from ucrel import rel

W, H = 1280, 786
MC, MRX, MRY = 380, 172, 31
IC, IRX, IRY = 866, 192, 31

R = [104, 196, 288, 376, 470, 558]          # filas columna principal
RI = [104, 196, 288, 376]                   # filas columna de include


def build(uid='uc2'):
    s = [k.svg_open(W, H, uid, 'MS Productos: detalle de casos de uso con include y extend'), k.defs(uid)]
    s.append(f'<rect x="0" y="0" width="{W}" height="{H}" fill="#ffffff"/>')

    s.append(f'<rect x="152" y="40" width="940" height="582" rx="14" fill="#f8fbff" stroke="#0f4c8a" stroke-width="1.4" stroke-dasharray="8 5"/>')
    s.append(k.label(170, 66, 'MS Productos — detalle del módulo 1', size=11.4, color='#0f4c8a', anchor='start', bold=True))

    main = [
        ('UC-01', ['Registrar producto']),
        ('UC-04', ['Actualizar producto']),
        ('UC-05', ['Desactivar producto']),
        ('UC-06', ['Reactivar producto']),
        ('UC-02', ['Consultar producto por código']),
        ('UC-03', ['Listar productos', '(filtros y paginación)']),
    ]
    inc = [
        ('UC-18', ['Validar reglas', 'del producto']),
        ('UC-21', ['Rechazar actualización de', 'producto inactivo']),
        ('UC-19', ['Invalidar caché', 'del catálogo']),
        ('UC-20', ['Publicar evento', 'ProductoDesactivado']),
    ]
    for (uc, lines), y in zip(main, R):
        s.append(k.usecase(MC, y, MRX, MRY, uc, lines))
    kinds = ['include', 'extend', 'include', 'include']
    for (uc, lines), y, kd in zip(inc, RI, kinds):
        s.append(k.usecase(IC, y, IRX, IRY, uc, lines, kind=kd))

    E = lambda y: (MC, y, MRX, MRY)
    I = lambda y: (IC, y, IRX, IRY)

    # actores primarios
    s.append(k.actor(86, 196, ['Administrador', 'comercial'], 'rol ADMIN · PA-06'))
    s.append(k.actor(86, 494, ['Cliente', '(app de clientes)'], 'rol CLIENTE · PA-11'))
    for i, y in enumerate(R[:4]):
        s.append(k.conn([(103, 216), (MC - MRX - 2, y + (i - 1.5) * -3)], color='#4b6d92', width=1.15))
    for i, y in enumerate(R[4:]):
        s.append(k.conn([(103, 514), (MC - MRX - 2, y + (i - 0.5) * 4)], color='#4b6d92', width=1.15))

    # actores secundarios
    s.append(k.actor(1196, 250, ['Caché'], 'Caffeine / Redis · PA-02'))
    s.append(k.actor(1196, 424, ['Broker de eventos'], 'Kafka o RabbitMQ · COM-02'))
    s.append(k.conn([(1179, 270), k.ell_edge(*I(288), 1179, 270, pad=2)], color='#4b6d92', width=1.15))
    s.append(k.conn([(1179, 444), k.ell_edge(*I(376), 1179, 444, pad=2)], color='#4b6d92', width=1.15))

    # include / extend
    s.append(rel(E(104), I(104), uid, 'include', '«include»', t=0.42, dy=-10))
    s.append(rel(E(196), I(104), uid, 'include', '«include»', t=0.52, dy=-11))
    s.append(rel(E(196), I(288), uid, 'include', '«include»', t=0.20, dy=-10))
    s.append(rel(E(288), I(288), uid, 'include', '«include»', t=0.30, dy=-10))
    s.append(rel(E(376), I(288), uid, 'include', '«include»', t=0.80, dy=-10))
    s.append(rel(E(288), I(376), uid, 'include', '«include»', t=0.18, dy=-10))
    s.append(rel(I(196), E(196), uid, 'extend', '«extend»', t=0.36, dy=-10))

    # nota
    n, _ = k.note(690, 486, 392, [
        'UC-02 y UC-03 leen con @Cacheable("productos");',
        'UC-01, UC-04, UC-05 y UC-06 escriben y ejecutan',
        'UC-19: @CacheEvict(allEntries = true) (PA-02, RN-06).',
    ])
    s.append(n)

    s.append(k.legend(40, 646, 520, [
        ('include', 'Caso de uso «include» (obligatorio en el flujo base)'),
        ('extend', 'Caso de uso «extend» (flujo alternativo o de error)'),
        ('dash', 'Dependencia «include» / «extend»: apunta al caso base'),
        ('actor', 'Actor primario (rol) o secundario (sistema)'),
    ]))
    s.append('</svg>')
    return '\n'.join(s)
