# -*- coding: utf-8 -*-
"""Arquitectura 3 - paquetes y regla de dependencia de los dos microservicios."""
import arkit as a
import svgkit as k

W, H = 1200, 566

LAYERS = [
    (110, 'domain', ['model', 'port.in', 'port.out']),
    (232, 'application', None),
    (354, 'infrastructure', None),
]


def _col(x, uid, pkg, app_chips, infra_chips):
    o = []
    sub = f'com.banca.tecnica.{pkg}'
    o.append(a.layer(x, 110, 450, 88, 'domain', sub + '.domain', ['model', 'port.in', 'port.out'], 'domain'))
    o.append(a.layer(x, 232, 450, 88, 'application', sub + '.application', app_chips, 'application'))
    o.append(a.layer(x, 354, 450, 88, 'infrastructure', sub + '.infrastructure', infra_chips, 'infrastructure'))
    cx = x + 225
    # dependencias permitidas: infrastructure -> application -> domain
    o.append(a.arrow([(cx, 354), (cx, 320)], uid=uid, dash='5 4', end='o', color='#4b6d92', width=1.3))
    o.append(a.arrow([(cx, 232), (cx, 198)], uid=uid, dash='5 4', end='o', color='#4b6d92', width=1.3))
    o.append(a.lab(cx + 12, 341, 'depende de', size=8.2, anchor='start', mono=False))
    o.append(a.lab(cx + 12, 219, 'depende de', size=8.2, anchor='start', mono=False))
    # la flecha que no existe: domain -> infrastructure
    ax = x + 450 + 26
    o.append(a.arrow([(x + 450, 154), (ax, 154), (ax, 398), (x + 450, 398)], uid=uid, dash='5 4', end='o', color='#b91c1c', width=1.3))
    o.append(f'<line x1="{ax - 7}" y1="269" x2="{ax + 7}" y2="283" stroke="#b91c1c" stroke-width="2.2" stroke-linecap="round"/>')
    o.append(f'<line x1="{ax + 7}" y1="269" x2="{ax - 7}" y2="283" stroke="#b91c1c" stroke-width="2.2" stroke-linecap="round"/>')
    o.append(f'<text x="{ax + 19}" y="280" font-size="8.2" font-weight="700" fill="#b91c1c" transform="rotate(-90 {ax + 19} 280)" text-anchor="middle">prohibido</text>')
    return ''.join(o)


def build(uid='ar3'):
    o = [k.svg_open(W, H, uid, 'Arquitectura: paquetes y regla de dependencia de los dos microservicios'), a.defs(uid)]
    o.append(f'<rect x="0" y="0" width="{W}" height="{H}" fill="#ffffff"/>')
    o.append(k.label(40, 32, 'Arquitectura · paquetes y regla de dependencia (PA-01)', size=11.0, color='#0f4c8a', anchor='start', bold=True))
    o.append(k.label(40, 50, 'Cada columna es un microservicio y cada caja, un paquete con lo que contiene. Las flechas discontinuas son dependencias: siempre hacia dentro.', size=9.6, anchor='start'))

    o.append(k.label(70, 98, 'ms-productos', size=10.4, color='#12223a', anchor='start', bold=True))
    o.append(k.label(650, 98, 'ms-solicitudes', size=10.4, color='#12223a', anchor='start', bold=True))
    o.append(_col(70, uid, 'productos', ['GestionProductosServicio'], ['web', 'persistence', 'messaging', 'config']))
    o.append(_col(650, uid, 'solicitudes', ['GestionSolicitudesServicio', 'IdempotenciaStore'], ['web', 'persistence', 'client', 'messaging', 'config']))

    n, _ = k.note(40, 470, 1120, [
        'infrastructure conoce a application y application conoce a domain; nunca al revés. domain no importa Spring ni JPA:',
        'los puertos son interfaces que declara domain y que infrastructure implementa. ms-solicitudes añade client y messaging.',
        'El resto de la estructura es la misma en los dos servicios.',
    ], title='PA-01 · regla de dependencia')
    o.append(n)

    o.append('</svg>')
    return '\n'.join(o)
