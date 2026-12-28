# -*- coding: utf-8 -*-
"""Diagrama 1 — casos de uso, vista general."""
import svgkit as k

W, H = 1240, 1140
CX, RX, RY = 590, 224, 32
X0 = CX - RX          # 366 borde izquierdo de las elipses
X1 = CX + RX          # 814 borde derecho

ROWS_A = [138, 212, 286, 360, 434, 508]
ROWS_B = [630, 704, 778, 852, 926]


def build(uid='uc1'):
    s = [k.svg_open(W, H, uid, 'Diagrama de casos de uso: vista general del sistema bancario'), k.defs(uid)]
    s.append(f'<rect x="0" y="0" width="{W}" height="{H}" fill="#ffffff"/>')

    # --- límite del sistema
    s.append(f'<rect x="300" y="28" width="580" height="966" rx="14" fill="#f8fbff" stroke="#0f4c8a" stroke-width="1.5" stroke-dasharray="8 5"/>')
    s.append(k.label(318, 52, 'Sistema bancario — catálogo de productos y solicitudes de apertura', size=11.6, color='#0f4c8a', anchor='start', bold=True))

    # --- paquetes
    s.append(f'<rect x="316" y="70" width="548" height="482" rx="10" fill="none" stroke="#b7d2e8" stroke-width="1.1"/>')
    s.append(f'<rect x="316" y="70" width="548" height="26" rx="10" fill="#e8f2fb"/>')
    s.append(k.label(330, 87, 'MÓDULO 1 · CATÁLOGO DE PRODUCTOS  (MS Productos)', size=8.8, color='#0f4c8a', anchor='start', bold=True))
    s.append(f'<rect x="316" y="570" width="548" height="398" rx="10" fill="none" stroke="#b7d2e8" stroke-width="1.1"/>')
    s.append(f'<rect x="316" y="570" width="548" height="26" rx="10" fill="#e8f2fb"/>')
    s.append(k.label(330, 587, 'MÓDULO 2 · SOLICITUDES DE APERTURA  (MS Solicitudes)', size=8.8, color='#0f4c8a', anchor='start', bold=True))

    # --- casos de uso módulo 1
    mod1 = [
        ('UC-01', ['Registrar producto']),
        ('UC-02', ['Consultar producto por código']),
        ('UC-03', ['Listar productos', '(filtros y paginación)']),
        ('UC-04', ['Actualizar producto']),
        ('UC-05', ['Desactivar producto']),
        ('UC-06', ['Reactivar producto']),
    ]
    for (uc, lines), y in zip(mod1, ROWS_A):
        s.append(k.usecase(CX, y, RX, RY, uc, lines))

    mod2 = [
        ('UC-07', ['Crear solicitud de apertura']),
        ('UC-08', ['Aprobar solicitud pendiente']),
        ('UC-09', ['Consultar solicitud por identificador']),
        ('UC-10', ['Listar solicitudes de un cliente']),
        ('UC-11', ['Rechazar solicitudes pendientes', 'por producto desactivado']),
    ]
    for (uc, lines), y in zip(mod2, ROWS_B):
        s.append(k.usecase(CX, y, RX, RY, uc, lines))

    # --- actores primarios
    adm = (108, 148)
    cli = (108, 392)
    ase = (108, 782)

    s.append(k.actor(*adm, ['Administrador', 'comercial'], 'rol ADMIN · PA-06'))
    s.append(k.actor(*cli, ['Cliente', '(app / portal)'], 'rol CLIENTE · PA-11'))
    s.append(k.actor(*ase, ['Asesor', 'comercial'], 'rol ASESOR · PA-06'))

    def fan(actor_xy, rows, first=0):
        ax, ay = actor_xy[0] + 17, actor_xy[1] + 20
        n = len(rows)
        for i, (row, off) in enumerate(rows):
            dy = (i - (n - 1) / 2) * 2.2
            s.append(k.conn([(ax, ay), (X0 - 2, row + off + dy)], color='#4b6d92', width=1.15))

    fan(adm, [(y, 0) for y in ROWS_A])
    fan(cli, [(ROWS_A[2], -6), (ROWS_B[0], 0)])
    fan(ase, [(ROWS_B[1], 0), (ROWS_B[2], 0), (ROWS_B[3], 0)])

    # --- actor secundario: broker
    brk = (1078, 742)
    s.append(k.actor(*brk, ['Broker de eventos'], 'Kafka o RabbitMQ · COM-02'))
    s.append(k.conn([(brk[0] - 17, brk[1] + 20), (X1 + 2, ROWS_A[4] + 4)], color='#4b6d92', width=1.15))
    s.append(k.conn([(brk[0] - 17, brk[1] + 20), (X1 + 2, ROWS_B[4] - 4)], color='#4b6d92', width=1.15))
    s.append(k.label(938, 626, '«publica»', anchor='middle', bg=True, color='#0f4c8a', size=10.2))
    s.append(k.label(940, 830, '«consume»', anchor='middle', bg=True, color='#0f4c8a', size=10.2))

    # --- nota
    n1, _ = k.note(520, 1010, 330,
                   ['Los servicios transversales (JWT, correlation-id,',
                    'API Gateway, caché, resiliencia) son «include» de',
                    'todos los casos de uso: ver el diagrama 5.'])
    s.append(n1)

    # --- leyenda
    s.append(k.legend(24, 1004, 470, [
        ('elli', 'Caso de uso, identificado con su código'),
        ('line', 'Asociación: el actor participa en el caso'),
        ('actor', 'Actor primario (rol) o secundario (sistema)'),
        ('dash', '«include» / «extend» (diagramas 2, 3 y 4)'),
    ]))
    s.append('</svg>')
    return '\n'.join(s)

