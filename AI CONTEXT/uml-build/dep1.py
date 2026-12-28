# -*- coding: utf-8 -*-
"""Despliegue 1 - nodos y artefactos: host con Docker, red del compose, siete contenedores y sus volumenes."""
import arkit as a
import depkit as d
import svgkit as k

W, H = 1200, 744

NOTE_PUERTOS = [
    'Al host solo salen 4200 y 8080.',
    '8081, 8082, 5432 y 9092 viven',
    'en la red del compose: desde',
    'fuera no se llega a las bases.',
]
NOTE_ENTORNO = [
    'POSTGRES_USER · POSTGRES_PASSWORD',
    'JWT_SECRET · JWT_ISSUER',
    'salen del .env, que no se versiona;',
    '.env.example va al lado.',
]
NOTE_IMAGENES = [
    'maven:3.9-eclipse-temurin-17 compila',
    'y temurin:17-jre-alpine ejecuta.',
]


def build(uid='dp1'):
    o = [k.svg_open(W, H, uid, 'Despliegue: host con Docker, red del compose, siete contenedores, volumenes y puertos'), a.defs(uid)]
    o.append(f'<rect x="0" y="0" width="{W}" height="{H}" fill="#ffffff"/>')
    o.append(k.label(40, 32, 'Despliegue · nodos y artefactos', size=11.0, color='#0f4c8a', anchor='start', bold=True))
    o.append(k.label(40, 50, 'Lo que corre en el equipo de quien evalúa: un host con Docker, la red del compose, siete contenedores y tres volúmenes. Solo dos puertos se publican al host.', size=9.6, anchor='start'))

    # marcos
    o.append(d.frame(24, 72, 1152, 618, '«device»', 'Equipo del evaluador — solo Git y Docker', right='docker compose up --build', strong=True))
    o.append(d.frame(44, 140, 1112, 464, '«network»', 'default (bridge) — cada contenedor se resuelve por su nombre de servicio', right='ningún puerto interno sale al host', dash='7 5'))

    # fila A: entrada
    b, _ = d.node(110, 178, 330, 'frontend', '«container»', ['imagen: nginx:1.27-alpine', 'artefacto: dist/ + nginx.conf', 'publica :4200 → :80'], kind='fe')
    o.append(b)
    b, _ = d.node(560, 178, 330, 'api-gateway', '«container»', ['imagen: temurin:17-jre-alpine', 'artefacto: api-gateway.jar', 'publica :8080 → :8080'], kind='edge')
    o.append(b)

    # fila B: servicios
    b, _ = d.node(110, 318, 330, 'ms-productos', '«container»', ['imagen: temurin:17-jre-alpine', 'artefacto: ms-productos.jar', 'health: /actuator/health'], kind='svc')
    o.append(b)
    b, _ = d.node(560, 318, 330, 'ms-solicitudes', '«container»', ['imagen: temurin:17-jre-alpine', 'artefacto: ms-solicitudes.jar', 'health: /actuator/health'], kind='svc')
    o.append(b)

    # fila C: datos
    b, _ = d.node(80, 452, 300, 'db-productos', '«container»', ['imagen: postgres:16-alpine', 'base: ms_productos', 'health: pg_isready'], kind='db')
    o.append(b)
    b, _ = d.node(440, 452, 300, 'db-solicitudes', '«container»', ['imagen: postgres:16-alpine', 'base: ms_solicitudes', 'health: pg_isready'], kind='db')
    o.append(b)
    b, _ = d.node(800, 452, 300, 'kafka', '«container»', ['imagen: apache/kafka · KRaft', 'topic: productos.eventos', 'auto-create: false'], kind='broker')
    o.append(b)

    # volumenes colgados de los nodos de datos
    for cx, name in ((230, 'pg-productos'), (590, 'pg-solicitudes'), (950, 'kafka-data')):
        o.append(k.conn([(cx, 559.6), (cx, 618)], color='#64748b', width=1.2, dash='4 3', uid=uid))
        o.append(d.volume(cx - 85, 618, 170, name))

    # notas de la derecha
    n, _ = k.note(910, 170, 232, NOTE_PUERTOS, title='PA-05 · dos puertos')
    o.append(n)
    n, _ = k.note(910, 282, 232, NOTE_ENTORNO, title='ENT-04 · entorno')
    o.append(n)
    n, _ = k.note(910, 386, 232, NOTE_IMAGENES, title='RT-06 · imágenes')
    o.append(n)

    # leyenda
    leg, _ = a.legend_row(110, 724, [('#3f4f63', 'Frontend'), ('#0b3d70', 'API Gateway'), ('#0f4c8a', 'Microservicio'), ('#0f766e', 'Base de datos'), ('#a15c07', 'Broker Kafka'), ('#64748b', 'Volumen')])
    o.append(leg)

    o.append('</svg>')
    return '\n'.join(o)
