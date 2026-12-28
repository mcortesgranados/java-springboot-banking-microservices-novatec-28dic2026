# -*- coding: utf-8 -*-
"""Diagrama 4 — MS Solicitudes: aprobar, consultar y consumir el evento."""
import svgkit as k
from ucrel import rel

W, H = 1280, 780


def build(uid='uc4'):
    s = [k.svg_open(W, H, uid, 'MS Solicitudes: aprobar, consultar y consumir eventos'), k.defs(uid)]
    s.append(f'<rect x="0" y="0" width="{W}" height="{H}" fill="#ffffff"/>')
    s.append(f'<rect x="152" y="40" width="958" height="562" rx="14" fill="#f8fbff" stroke="#0f4c8a" stroke-width="1.4" stroke-dasharray="8 5"/>')
    s.append(k.label(170, 66, 'MS Solicitudes — aprobar, consultar y reaccionar a eventos', size=11.4, color='#0f4c8a', anchor='start', bold=True))

    rows = {'UC-08': 150, 'UC-09': 246, 'UC-10': 340, 'UC-11': 438}
    texts = {
        'UC-08': ['Aprobar solicitud pendiente'],
        'UC-09': ['Consultar solicitud', 'por identificador'],
        'UC-10': ['Listar solicitudes', 'de un cliente'],
        'UC-11': ['Rechazar solicitudes pendientes', 'por producto desactivado'],
    }
    for uc, y in rows.items():
        s.append(k.usecase(380, y, 180, 33, uc, texts[uc]))
    s.append(k.usecase(886, 286, 200, 33, 'UC-27', ['Validar estado pendiente'], kind='include'))
    s.append(k.usecase(886, 438, 200, 33, 'UC-26', ['Verificar idempotencia', 'del evento'], kind='include'))

    # actores
    s.append(k.actor(84, 150, ['Asesor', 'comercial'], 'rol ASESOR · PA-06'))
    for y in (150, 246, 340):
        s.append(k.conn([(101, 170), (200, y + (y - 150) * 0.06)], color='#4b6d92', width=1.15))
    s.append(k.actor(84, 430, ['Broker de eventos'], 'Kafka · COM-02'))
    s.append(k.conn([(101, 450), (200, 445)], color='#4b6d92', width=1.15))

    s.append(k.actor(1198, 470, ['BD solicitudes'], 'tabla evento_procesado'))
    s.append(k.conn([(1181, 490), k.ell_edge(886, 438, 200, 33, 1181, 490, pad=3)], color='#4b6d92', width=1.15))

    # include
    s.append(rel((380, 150, 180, 33), (886, 286, 200, 33), uid, 'include', '«include»', t=0.62, dy=-10))
    s.append(rel((380, 438, 180, 33), (886, 286, 200, 33), uid, 'include', '«include»', t=0.55, dy=-10))
    s.append(rel((380, 438, 180, 33), (886, 438, 200, 33), uid, 'include', '«include»', t=0.5, dy=-10))

    n, _ = k.note(676, 512, 400, [
        'UC-26: si el eventoId ya está en evento_procesado (PK) el',
        'consumo termina sin efectos; si no, se rechazan las solicitudes',
        'pendientes y se registra el id en la misma transacción (PA-04).',
    ])
    s.append(n)

    s.append(k.legend(40, 632, 560, [
        ('include', 'Caso incluido: se ejecuta siempre dentro del caso base'),
        ('dash', 'Dependencia «include»: apunta al caso incluido'),
        ('actor', 'Actor primario (rol) o secundario (sistema)'),
    ]))
    s.append('</svg>')
    return '\n'.join(s)
