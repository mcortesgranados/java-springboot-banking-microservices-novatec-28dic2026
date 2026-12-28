# -*- coding: utf-8 -*-
"""Diagrama de clases 4 — arquitectura hexagonal del MS Solicitudes."""
import svgkit as k

W, H = 1180, 962


def build(uid='cd4'):
    s = [k.svg_open(W, H, uid, 'Arquitectura hexagonal del microservicio de solicitudes'), k.defs(uid)]
    s.append(f'<rect x="0" y="0" width="{W}" height="{H}" fill="#ffffff"/>')
    s.append(k.label(40, 34, 'MS Solicitudes · puertos y adaptadores (arquitectura hexagonal, PA-01)', size=11.0, color='#0f4c8a', anchor='start', bold=True))

    c, _ = k.cbox(48, 64, 380, 'SolicitudController', 'adapter', 'adaptador de entrada · REST', uid=uid,
                  attrs=['- casoUso: GestionSolicitudesUseCase'],
                  methods=['+ POST /api/solicitudes', '+ POST /api/solicitudes/{id}/aprobacion',
                           '+ GET /api/solicitudes/{id}', '+ GET /api/solicitudes?documento=...'])
    s.append(c)

    li, _ = k.cbox(470, 64, 380, 'ProductoDesactivadoListener', 'adapter', 'adaptador de entrada · mensajería', uid=uid,
                   attrs=['- casoUso: GestionSolicitudesUseCase', '- idempotencia: IdempotenciaStore'],
                   methods=['+ onProductoDesactivado(evento): void'])
    s.append(li)

    p, _ = k.cbox(200, 300, 420, 'GestionSolicitudesUseCase', 'port', 'puerto de entrada', uid=uid,
                  methods=['+ crear(cmd): Solicitud', '+ aprobar(id, asesor): Solicitud',
                           '+ consultar(id): Solicitud', '+ listarPorCliente(doc, page): Page<Solicitud>',
                           '+ rechazarPendientes(codigo, eventoId): int'])
    s.append(p)

    sv, _ = k.cbox(48, 520, 400, 'GestionSolicitudesServicio', 'service', 'servicio de aplicación', uid=uid,
                   attrs=['- repositorio: SolicitudRepository', '- catalogo: ProductoCatalogoPort',
                          '- validador: ValidadorSolicitud'],
                   methods=['+ crear(cmd): Solicitud', '+ aprobar(id, asesor): Solicitud',
                            '+ consultar(id): Solicitud', '+ listarPorCliente(doc, page)',
                            '+ rechazarPendientes(codigo, eventoId): int'])
    s.append(sv)

    rp, _ = k.cbox(560, 520, 280, 'SolicitudRepository', 'port', 'puerto de salida', uid=uid,
                   methods=['+ guardar(Solicitud): Solicitud', '+ buscarPorId(id): Optional<Solicitud>',
                            '+ existePendiente(doc, codigo): boolean', '+ listarPorCliente(doc, page)',
                            '+ rechazarPendientes(codigo): int'])
    s.append(rp)

    cp, _ = k.cbox(560, 690, 280, 'ProductoCatalogoPort', 'port', 'puerto de salida', uid=uid,
                   methods=['+ obtenerProducto(codigo): Producto'])
    s.append(cp)

    ra, _ = k.cbox(880, 520, 280, 'SolicitudJpaAdapter', 'adapter', 'adaptador de salida · JPA', uid=uid,
                   attrs=['- jpa: SolicitudJpaRepository', '- mapper: SolicitudMapper'],
                   methods=['+ guardar(Solicitud): Solicitud', '+ buscarPorId(id): Optional<Solicitud>',
                            '+ existePendiente(doc, codigo): boolean'])
    s.append(ra)

    ca, _ = k.cbox(560, 790, 300, 'ProductoClienteRest', 'adapter', 'adaptador de salida · REST', uid=uid,
                   attrs=['- restClient: RestClient', '- cbFactory: CircuitBreakerFactory', '- retry: RetryRegistry'],
                   methods=['+ obtenerProducto(codigo): Producto', '- fallback(codigo, ex): Producto'])
    s.append(ca)

    ag, _ = k.cbox(48, 780, 300, 'Solicitud', 'entity', 'agregado (ver diagrama 2)', uid=uid,
                   attrs=['- estado: EstadoSolicitud', '- motivoRechazo: MotivoRechazo'],
                   methods=['+ crear(datos, producto): Solicitud', '+ aprobar(asesor): void', '+ rechazar(motivo): void'])
    s.append(ag)

    # conexiones
    s.append(k.conn([(238, 226), (238, 300)], color='#4b6d92', width=1.3, dash='6 4', end='open', uid=uid))
    s.append(k.label(246, 270, '«usa»', size=9.2, anchor='start', color='#4b6d92'))
    s.append(k.conn([(600, 190), (540, 300)], color='#4b6d92', width=1.3, dash='6 4', end='open', uid=uid))
    s.append(k.label(600, 250, '«usa»', size=9.2, anchor='start', color='#4b6d92'))

    s.append(k.conn([(248, 520), (248, 448)], color='#0f4c8a', width=1.35, dash='6 4', end='tri', uid=uid))
    s.append(k.label(256, 494, 'implementa', size=9.2, anchor='start', color='#0f4c8a'))

    s.append(k.conn([(448, 580), (560, 580)], color='#4b6d92', width=1.3, dash='6 4', end='open', uid=uid))
    s.append(k.label(504, 571, '«guarda»', size=9.2, color='#4b6d92'))
    s.append(k.conn([(448, 722), (560, 722)], color='#4b6d92', width=1.3, dash='6 4', end='open', uid=uid))
    s.append(k.label(504, 713, '«valida»', size=9.2, color='#4b6d92'))
    s.append(k.conn([(198, 718), (198, 780)], color='#4b6d92', width=1.3, dash='6 4', end='open', uid=uid))

    s.append(k.conn([(880, 590), (842, 590)], color='#0f4c8a', width=1.35, dash='6 4', end='tri', uid=uid))
    s.append(k.conn([(700, 790), (700, 768)], color='#0f4c8a', width=1.35, dash='6 4', end='tri', uid=uid))

    n1, _ = k.note(880, 64, 280, [
        'PA-03: timeout de 2 s, dos',
        'reintentos con espera y circuit',
        'breaker sobre la llamada a',
        'productos. Si el circuito abre,',
        'el fallback responde 503 con un',
        'mensaje claro para reintentar',
        '(COM-03).',
    ], title='resiliencia')
    s.append(n1)

    s.append('</svg>')
    return '\n'.join(s)
