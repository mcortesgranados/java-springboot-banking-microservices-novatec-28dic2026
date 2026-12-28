# -*- coding: utf-8 -*-
"""Diagrama de clases 1 — dominio de productos."""
import svgkit as k

W, H = 1090, 786


def build(uid='cd1'):
    s = [k.svg_open(W, H, uid, 'Diagrama de clases del dominio de productos'), k.defs(uid)]
    s.append(f'<rect x="0" y="0" width="{W}" height="{H}" fill="#ffffff"/>')
    s.append(k.label(40, 34, 'Dominio de productos · paquete productos.domain.model', size=11.0, color='#0f4c8a', anchor='start', bold=True))

    # --- agregado
    b, h = k.cbox(40, 56, 620, 'Producto', kind='entity', stereo='agregado · raíz de consistencia', uid=uid,
                  attrs=['- id: UUID',
                         '- codigo: CodigoProducto',
                         '- nombre: String',
                         '- tipo: TipoProducto',
                         '- descripcion: String',
                         '- tasaAnual: TasaInteres',
                         '- montoMinimo: Monto',
                         '- moneda: Moneda',
                         '- estado: EstadoProducto',
                         '- creadoEn: Instant',
                         '- actualizadoEn: Instant',
                         '- version: long'],
                  methods=['+ registrar(datos): Producto',
                           '+ actualizar(datos): void',
                           '+ desactivar(): void',
                           '+ reactivar(): void',
                           '+ estaActivo(): boolean',
                           '- validarActualizable(): void',
                           '- validarMonedaPermitida(): void'])
    s.append(b)
    pb = 56 + h                                     # 470

    # --- objetos de valor
    vo_y = pb + 66
    v1, h1 = k.cbox(40, vo_y, 195, 'CodigoProducto', 'vo', 'objeto de valor', uid=uid,
                    attrs=['- valor: String'],
                    methods=['+ CodigoProducto(valor)', '+ equals(otro): boolean', '+ hashCode(): int'])
    v2, h2 = k.cbox(245, vo_y, 195, 'TasaInteres', 'vo', 'objeto de valor', uid=uid,
                    attrs=['- porcentaje: BigDecimal'],
                    methods=['+ TasaInteres(valor)', '+ valor(): BigDecimal'])
    v3, h3 = k.cbox(450, vo_y, 195, 'Monto', 'vo', 'objeto de valor', uid=uid,
                    attrs=['- importe: BigDecimal'],
                    methods=['+ Monto(importe)', '+ esMayorQue(otro): boolean', '+ sumar(otro): Monto'])
    s += [v1, v2, v3]

    # --- composiciones
    for cx, role in ((137, 'código'), (342, 'tasa'), (547, 'mínimo')):
        s.append(k.conn([(cx, pb), (cx, vo_y)], color='#0f4c8a', width=1.3, start='dia', uid=uid))
        s.append(k.label(cx + 7, pb + 15, '1', size=9.6, anchor='start'))
        s.append(k.label(cx + 7, pb + 29, role, size=9.8, anchor='start', color='#0f4c8a'))
        s.append(k.label(cx + 7, vo_y - 8, '1', size=9.6, anchor='start'))

    # --- enumeraciones
    ex = 800
    e1, eh1 = k.cbox(ex, 56, 250, 'TipoProducto', 'enum', 'enumeración', uid=uid,
                     attrs=['CUENTA_AHORROS', 'CUENTA_CORRIENTE', 'CDT', 'TARJETA_CREDITO', 'CREDITO_CONSUMO'],
                     methods=['+ admite(moneda): boolean'])
    s.append(e1)
    e2, eh2 = k.cbox(ex, 300, 250, 'Moneda', 'enum', 'enumeración', uid=uid, attrs=['COP', 'USD'])
    s.append(e2)
    e3, eh3 = k.cbox(ex, 440, 250, 'EstadoProducto', 'enum', 'enumeración', uid=uid, attrs=['ACTIVO', 'INACTIVO'])
    s.append(e3)

    for y, name in ((120, 'tipo'), (345, 'moneda'), (485, 'estado')):
        s.append(k.conn([(660, y), (ex, y)], color='#4b6d92', width=1.25))
        s.append(k.label(730, y - 8, name, size=9.8, bg=True, color='#0f4c8a'))
        s.append(k.label(668, y - 6, '1', size=9.6, anchor='start'))
        s.append(k.label(ex - 12, y - 6, '1', size=9.6, anchor='end'))

    # --- nota
    n, _ = k.note(700, 540, 350, [
        'RN-01: el código es un objeto de valor inmutable;',
        'no existe operación para cambiarlo.',
        'RN-02: TasaInteres (0–100) y Monto (≥ 0) validan',
        'en el constructor: un objeto inválido no existe.',
        'RN-03: TipoProducto.admite(moneda) resuelve USD.',
        'RN-04: actualizar() exige estado ACTIVO.',
    ], title='invariantes del agregado')
    s.append(n)

    s.append(k.legend(700, 676, 350, [
        ('dia', 'Composición: el agregado posee la parte'),
        ('line', 'Asociación con multiplicidad y rol'),
    ], title='RELACIONES'))
    s.append('</svg>')
    return '\n'.join(s)
