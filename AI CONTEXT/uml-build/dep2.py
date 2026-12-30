# -*- coding: utf-8 -*-
"""Despliegue 2 - orden de arranque: quien espera a quien segun depends_on y los healthchecks."""
import arkit as a
import depkit as d
import svgkit as k

W, H = 1200, 540

CAPS = [
    (160, '1 · datos y broker'),
    (485, '2 · migran y se declaran sanos'),
    (805, '3 · entrada única'),
    (1080, '4 · SPA'),
]


def build(uid='dp2'):
    o = [k.svg_open(W, H, uid, 'Despliegue: orden de arranque con depends_on y healthchecks'), a.defs(uid)]
    o.append(f'<rect x="0" y="0" width="{W}" height="{H}" fill="#ffffff"/>')
    o.append(k.label(40, 32, 'Despliegue · orden de arranque (docker compose up --build)', size=11.0, color='#0f4c8a', anchor='start', bold=True))
    o.append(k.label(40, 50, 'Cada flecha es un depends_on del compose: service_healthy espera a que el healthcheck pase; service_started se conforma con que el contenedor arranque.', size=9.6, anchor='start'))

    for cx, txt in CAPS:
        o.append(k.label(cx, 100, txt, size=8.8, color='#53647a', anchor='middle', bold=True))

    # columna 1: datos y broker
    o.append(d.sbox(40, 118, 240, 'db-productos', ['pg_isready · :5432', 'base ms_productos'], kind='db'))
    o.append(d.sbox(40, 232, 240, 'kafka', ['apache/kafka · KRaft', 'kafka-broker-api-versions.sh'], kind='broker'))
    o.append(d.sbox(40, 346, 240, 'db-solicitudes', ['pg_isready · :5432', 'base ms_solicitudes'], kind='db'))
    # columna 2: servicios
    o.append(d.sbox(360, 118, 250, 'ms-productos', ['Flyway V1 · /actuator/health', 'crea el topic'], kind='svc'))
    o.append(d.sbox(360, 346, 250, 'ms-solicitudes', ['Flyway V1 y V2 · health', 'consume el topic'], kind='svc'))
    # columna 3 y 4
    o.append(d.sbox(680, 232, 250, 'api-gateway', ['rutas por prefijo', 'espera a los dos servicios'], kind='edge'))
    o.append(d.sbox(990, 232, 180, 'frontend', ['nginx :80', 'sirve la SPA'], kind='fe'))

    # flechas
    o.append(d.arrow([(280, 151), (360, 151)], uid=uid))
    o.append(d.lab(320, 143, 'healthy'))
    o.append(d.arrow([(280, 265), (360, 172)], uid=uid))
    o.append(d.lab(322, 212, 'healthy'))
    o.append(d.arrow([(280, 265), (360, 358)], uid=uid))
    o.append(d.lab(322, 318, 'healthy'))
    o.append(d.arrow([(280, 379), (360, 379)], uid=uid))
    o.append(d.lab(320, 371, 'healthy'))
    o.append(d.arrow([(610, 151), (680, 252)], uid=uid))
    o.append(d.lab(648, 196, 'healthy'))
    o.append(d.arrow([(610, 379), (680, 278)], uid=uid))
    o.append(d.lab(648, 333, 'healthy'))
    o.append(d.arrow([(930, 265), (990, 265)], uid=uid))
    o.append(d.lab(960, 257, 'started'))

    n, _ = k.note(40, 452, 1120, [
        'docker compose up --build construye las imágenes y levanta en este orden: si un healthcheck no pasa, lo que depende de él no arranca y el compose lo dice.',
        'kafka lleva healthcheck (kafka-broker-api-versions.sh) y los dos servicios lo esperan en service_healthy. Flyway migra al arrancar cada servicio y el topic lo crea ms-productos con su bean NewTopic.',
    ], title='RT-06 · orden de arranque')
    o.append(n)

    o.append('</svg>')
    return '\n'.join(o)
