# -*- coding: utf-8 -*-
"""Diagrama 5 — casos de uso transversales (puntos adicionales)."""
import svgkit as k
from ucrel import rel

W, H = 1300, 640


def build(uid='uc5'):
    s = [k.svg_open(W, H, uid, 'Casos de uso transversales: seguridad, gateway, correlación y documentación'), k.defs(uid)]
    s.append(f'<rect x="0" y="0" width="{W}" height="{H}" fill="#ffffff"/>')
    s.append(f'<rect x="152" y="40" width="946" height="392" rx="14" fill="#f8fbff" stroke="#0f4c8a" stroke-width="1.4" stroke-dasharray="8 5"/>')
    s.append(k.label(170, 66, 'Servicios transversales · se aplican a los dos microservicios', size=11.4, color='#0f4c8a', anchor='start', bold=True))

    L = {'UC-17': 120, 'UC-15': 250, 'UC-16': 380}
    R = {'UC-12': 120, 'UC-13': 250, 'UC-14': 380}
    lt = {'UC-17': ['Mostrar catálogo y formulario', 'de solicitud (Angular)'],
          'UC-15': ['Enrutar la petición', 'en el API Gateway'],
          'UC-16': ['Consultar la documentación', 'OpenAPI / Swagger']}
    rt = {'UC-12': ['Autenticar la petición', 'con JWT'],
          'UC-13': ['Autorizar según el rol', '(ADMIN / ASESOR / CLIENTE)'],
          'UC-14': ['Propagar el id de correlación', 'entre servicios y logs']}
    for uc, y in L.items():
        s.append(k.usecase(440, y, 180, 33, uc, lt[uc], kind='support'))
    for uc, y in R.items():
        s.append(k.usecase(880, y, 190, 33, uc, rt[uc], kind='support'))

    s.append(k.actor(88, 110, ['Cliente', '(navegador)'], 'PA-11'))
    s.append(k.conn([(105, 130), (260, 126)], color='#4b6d92', width=1.15))
    s.append(k.actor(88, 380, ['Desarrollador', '/ QA'], 'PA-08'))
    s.append(k.conn([(105, 400), (260, 386)], color='#4b6d92', width=1.15))
    s.append(k.actor(1214, 180, ['Servicio de', 'identidad (JWT)'], 'emite y firma · PA-06'))
    s.append(k.conn([(1197, 200), (1072, 128)], color='#4b6d92', width=1.15))
    s.append(k.conn([(1197, 200), (1072, 250)], color='#4b6d92', width=1.15))

    s.append(rel((440, 120, 180, 33), (440, 250, 180, 33), uid, 'include', '«include»', t=0.5, dy=-8))
    s.append(rel((440, 250, 180, 33), (880, 120, 190, 33), uid, 'include', '«include»', t=0.55, dy=-10))
    s.append(rel((440, 250, 180, 33), (880, 380, 190, 33), uid, 'include', '«include»', t=0.42, dy=-10))
    s.append(rel((880, 120, 190, 33), (880, 250, 190, 33), uid, 'include', '«include»', t=0.42, dy=-4, dx=52, anchor='start'))

    n1, _ = k.note(700, 462, 372, [
        'UC-17 llama siempre a UC-15; el Gateway valida el JWT',
        '(UC-12), decide por rol (UC-13) y reenvía la cabecera',
        'X-Correlation-Id (UC-14). El frontend nunca ve las',
        'credenciales de los microservicios.',
    ])
    s.append(n1)

    s.append(k.legend(40, 500, 600, [
        ('elli', 'Caso de uso transversal (no es un requisito funcional del PDF)'),
        ('dash', 'Dependencia «include»: se ejecuta en toda petición'),
        ('actor', 'Actor que origina el caso o sistema que lo soporta'),
    ]))
    s.append('</svg>')
    return '\n'.join(s)
