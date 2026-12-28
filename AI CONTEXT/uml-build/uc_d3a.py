# -*- coding: utf-8 -*-
"""Diagrama 3 — MS Solicitudes: crear solicitud (UC-07)."""
import svgkit as k
from ucrel import rel

W, H = 1280, 772


def build(uid='uc3'):
    s = [k.svg_open(W, H, uid, 'MS Solicitudes: detalle de crear solicitud de apertura'), k.defs(uid)]
    s.append(f'<rect x="0" y="0" width="{W}" height="{H}" fill="#ffffff"/>')
    s.append(f'<rect x="152" y="40" width="958" height="570" rx="14" fill="#f8fbff" stroke="#0f4c8a" stroke-width="1.4" stroke-dasharray="8 5"/>')
    s.append(k.label(170, 66, 'MS Solicitudes — crear solicitud de apertura', size=11.4, color='#0f4c8a', anchor='start', bold=True))

    main = (380, 300, 180, 33)
    r23 = (886, 104, 200, 33)
    r24 = (886, 200, 200, 33)
    r22 = (886, 300, 200, 33)
    r25 = (886, 426, 200, 33)

    s.append(k.usecase(*main, 'UC-07', ['Crear solicitud de apertura']))
    s.append(k.usecase(*r23, 'UC-23', ['Registrar solicitud rechazada', 'con su motivo'], kind='extend'))
    s.append(k.usecase(*r24, 'UC-24', ['Verificar solicitud pendiente', 'duplicada del cliente'], kind='include'))
    s.append(k.usecase(*r22, 'UC-22', ['Validar producto vía REST', '(existencia, estado, moneda, monto)'], kind='include'))
    s.append(k.usecase(*r25, 'UC-25', ['Aplicar resiliencia y responder', 'para reintentar'], kind='extend'))

    # actores
    s.append(k.actor(86, 296, ['Cliente', '(app Angular · PA-11)'], 'rol CLIENTE · PA-06'))
    s.append(k.conn([(103, 316), (200, 310)], color='#4b6d92', width=1.15))
    s.append(k.actor(1210, 356, ['MS Productos'], 'REST · COM-01'))
    s.append(k.conn([(1193, 376), (1088, 320)], color='#4b6d92', width=1.15))

    # relaciones
    s.append(rel(r23, main, uid, 'extend', '«extend»', t=0.5, dy=-10))
    s.append(rel(main, r24, uid, 'include', '«include»', t=0.5, dy=-11))
    s.append(rel(main, r22, uid, 'include', '«include»', t=0.5, dy=-11))
    s.append(rel(r25, r22, uid, 'extend', '«extend»', t=0.55, dy=-9))

    # nota
    n, _ = k.note(686, 496, 404, [
        'UC-25: si el catálogo no responde a tiempo, el adaptador',
        'aplica CircuitBreaker + Retry y el caso de uso responde 503',
        'con el id de correlación, sin crear ni aprobar la solicitud',
        '(COM-03, PA-03). UC-23 se dispara con cualquier motivo de',
        'UC-22 o de UC-24: la solicitud se guarda como RECHAZADA.',
    ])
    s.append(n)

    s.append(k.legend(40, 636, 560, [
        ('include', 'Caso incluido: se ejecuta siempre dentro de UC-07'),
        ('extend', 'Caso de extensión: flujo alternativo (motivo / error)'),
        ('dash', 'Dependencia «include» / «extend»: apunta al caso base'),
        ('actor', 'Actor primario (rol) o secundario (sistema)'),
    ]))
    s.append('</svg>')
    return '\n'.join(s)
