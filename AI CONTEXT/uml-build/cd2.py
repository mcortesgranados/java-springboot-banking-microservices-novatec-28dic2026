# -*- coding: utf-8 -*-
"""Diagrama de clases 2 — dominio de solicitudes."""
import svgkit as k

W, H = 1100, 836


def build(uid='cd2'):
    s = [k.svg_open(W, H, uid, 'Diagrama de clases del dominio de solicitudes'), k.defs(uid)]
    s.append(f'<rect x="0" y="0" width="{W}" height="{H}" fill="#ffffff"/>')
    s.append(k.label(40, 34, 'Dominio de solicitudes · paquete solicitudes.domain.model', size=11.0, color='#0f4c8a', anchor='start', bold=True))

    b, h = k.cbox(40, 56, 560, 'Solicitud', kind='entity', stereo='agregado · raíz de consistencia', uid=uid,
                  attrs=['- id: UUID',
                         '- documentoCliente: DocumentoCliente',
                         '- codigoProducto: CodigoProducto',
                         '- montoInicial: Monto',
                         '- moneda: Moneda',
                         '- estado: EstadoSolicitud',
                         '- motivoRechazo: MotivoRechazo',
                         '- producto: ProductoConsultado',
                         '- creadoEn: Instant',
                         '- actualizadoEn: Instant',
                         '- version: long'],
                  methods=['+ crear(datos, producto): Solicitud',
                           '+ aprobar(asesor): void',
                           '+ rechazar(motivo): void',
                           '+ estaPendiente(): boolean',
                           '+ esDelProducto(codigo): boolean',
                           '+ exigirEstadoPendiente(): void',
                           '- validarDocumento(): void'])
    s.append(b)
    pb = 56 + h                                   # 452

    # enumeraciones
    ex, ew = 720, 250
    e1, _ = k.cbox(ex, 56, ew, 'EstadoSolicitud', 'enum', 'enumeración', uid=uid,
                   attrs=['PENDIENTE', 'APROBADA', 'RECHAZADA'], methods=['+ esFinal(): boolean'])
    e2, _ = k.cbox(ex, 220, ew, 'Moneda', 'enum', 'enumeración', uid=uid, attrs=['COP', 'USD'])
    e3, _ = k.cbox(ex, 340, ew, 'MotivoRechazo', 'enum', 'enumeración', uid=uid,
                   attrs=['PRODUCTO_NO_EXISTE', 'PRODUCTO_INACTIVO', 'MONEDA_NO_COINCIDE',
                          'MONTO_INSUFICIENTE', 'PRODUCTO_DESACTIVADO'])
    s += [e1, e2, e3]

    for y, name in ((128, 'estado'), (267, 'moneda'), (418, 'motivo')):
        s.append(k.conn([(600, y), (ex, y)], color='#4b6d92', width=1.25))
        s.append(k.label(660, y - 8, name, size=9.8, bg=True, color='#0f4c8a'))
        s.append(k.label(608, y - 6, '1', size=9.6, anchor='start'))
        s.append(k.label(ex - 12, y - 6, '1', size=9.6, anchor='end'))

    # objetos de valor
    vy = pb + 68
    v1, _ = k.cbox(40, vy, 200, 'DocumentoCliente', 'vo', 'objeto de valor', uid=uid,
                   attrs=['- numero: String'],
                   methods=['+ DocumentoCliente(numero)', '+ equals(otro): boolean'])
    v2, _ = k.cbox(252, vy, 180, 'Monto', 'vo', 'objeto de valor', uid=uid,
                   attrs=['- importe: BigDecimal'],
                   methods=['+ Monto(importe)', '+ sumar(otro): Monto'])
    v3, _ = k.cbox(444, vy, 260, 'ProductoConsultado', 'vo', 'instantánea del catálogo', uid=uid,
                   attrs=['- codigo: String', '- nombre: String', '- moneda: String',
                          '- montoMinimo: BigDecimal', '- tasaAnual: BigDecimal', '- activo: boolean'],
                   methods=['+ cubreMonto(importe): boolean', '+ monedaCoincide(moneda): boolean'])
    s += [v1, v2, v3]

    for cx, role in ((140, 'cliente'), (342, 'monto'), (574, 'producto')):
        s.append(k.conn([(cx, pb), (cx, vy)], color='#0f4c8a', width=1.3, start='dia', uid=uid))
        s.append(k.label(cx + 7, pb + 15, '1', size=9.6, anchor='start'))
        s.append(k.label(cx + 7, pb + 29, role, size=9.8, anchor='start', color='#0f4c8a'))
        s.append(k.label(cx + 7, vy - 8, '1', size=9.6, anchor='start'))

    # servicio de dominio
    v, vh = k.cbox(730, 540, 320, 'ValidadorSolicitud', 'service', 'servicio de dominio', uid=uid,
                   methods=['+ validar(producto, monto, moneda): Motivo'])
    s.append(v)
    s.append(k.conn([(890, 540), (890, 492)], color='#4b6d92', width=1.25, dash='6 4', end='open', uid=uid))
    s.append(k.label(898, 520, 'devuelve', size=9.2, anchor='start', color='#4b6d92'))
    s.append(k.conn([(730, 580), (706, 580)], color='#4b6d92', width=1.25, dash='6 4', end='open', uid=uid))

    n, _ = k.note(730, 640, 340, [
        'valida() devuelve Optional<Motivo> con el primer',
        'motivo de rechazo, en este orden: PRODUCTO_NO_EXISTE,',
        'PRODUCTO_INACTIVO, MONEDA_NO_COINCIDE,',
        'MONTO_INSUFICIENTE. Si está vacío, la solicitud nace',
        'PENDIENTE. El orden es estable y se prueba en JUnit.',
    ], title='orden de validación')
    s.append(n)

    n2, _ = k.note(40, 756, 470, [
        'RN-05: índice único parcial (documento, codigo_producto)',
        'WHERE estado = PENDIENTE, más la verificación en el',
        'servicio. La base de datos es la última línea de defensa.',
    ], title='duplicados')
    s.append(n2)

    s.append('</svg>')
    return '\n'.join(s)
