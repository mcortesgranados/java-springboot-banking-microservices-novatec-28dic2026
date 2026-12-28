# -*- coding: utf-8 -*-
"""Diagrama de clases 3 — arquitectura hexagonal del MS Productos."""
import svgkit as k

W, H = 1180, 972


def build(uid='cd3'):
    s = [k.svg_open(W, H, uid, 'Arquitectura hexagonal del microservicio de productos'), k.defs(uid)]
    s.append(f'<rect x="0" y="0" width="{W}" height="{H}" fill="#ffffff"/>')
    s.append(k.label(40, 34, 'MS Productos · puertos y adaptadores (arquitectura hexagonal, PA-01)', size=11.0, color='#0f4c8a', anchor='start', bold=True))

    c, _ = k.cbox(48, 64, 360, 'ProductoController', 'adapter', 'adaptador de entrada · REST', uid=uid,
                  attrs=['- casoUso: GestionProductosUseCase'],
                  methods=['+ POST /api/productos', '+ GET /api/productos/{codigo}', '+ GET /api/productos?filtros',
                           '+ PUT /api/productos/{codigo}', '+ DELETE /api/productos/{codigo}'])
    s.append(c)

    p, _ = k.cbox(200, 300, 380, 'GestionProductosUseCase', 'port', 'puerto de entrada', uid=uid,
                  methods=['+ registrar(cmd): Producto', '+ consultarPorCodigo(codigo): Producto',
                           '+ listar(filtro, pagina): Page<Producto>', '+ actualizar(codigo, cmd): Producto',
                           '+ desactivar(codigo): void'])
    s.append(p)

    sv, _ = k.cbox(48, 520, 380, 'GestionProductosServicio', 'service', 'servicio de aplicación', uid=uid,
                   attrs=['- repositorio: ProductoRepository', '- eventos: ProductoEventoPublisher'],
                   methods=['+ registrar(cmd): Producto', '+ consultarPorCodigo(codigo): Producto',
                            '+ listar(filtro, pagina): Page<Producto>', '+ actualizar(codigo, cmd): Producto',
                            '+ desactivar(codigo): void'])
    s.append(sv)

    rp, _ = k.cbox(560, 520, 280, 'ProductoRepository', 'port', 'puerto de salida', uid=uid,
                   methods=['+ guardar(Producto): Producto', '+ buscar(codigo): Optional<Producto>',
                            '+ existePorCodigo(Codigo): boolean', '+ listar(criterios, page): Page<Producto>'])
    s.append(rp)

    ep, _ = k.cbox(560, 720, 280, 'ProductoEventoPublisher', 'port', 'puerto de salida', uid=uid,
                   methods=['+ publicar(evento): void'])
    s.append(ep)

    ra, _ = k.cbox(880, 520, 280, 'ProductoJpaAdapter', 'adapter', 'adaptador de salida · JPA', uid=uid,
                   attrs=['- jpa: ProductoJpaRepository', '- mapper: ProductoMapper'],
                   methods=['+ guardar(Producto): Producto', '+ buscar(codigo): Optional<Producto>',
                            '+ listar(criterios, page): Page<Producto>'])
    s.append(ra)

    ea, _ = k.cbox(560, 820, 280, 'KafkaEventoPublisher', 'adapter', 'adaptador de salida · mensajería', uid=uid,
                   attrs=['- kafka: KafkaTemplate<String, Evento>', '- topic: "productos.eventos"'],
                   methods=['+ publicar(evento): void'])
    s.append(ea)

    ag, _ = k.cbox(48, 780, 300, 'Producto', 'entity', 'agregado (ver diagrama 1)', uid=uid,
                   attrs=['- codigo: CodigoProducto', '- estado: EstadoProducto'],
                   methods=['+ registrar(datos): Producto', '+ actualizar(datos): void', '+ desactivar(): void'])
    s.append(ag)

    # dependencias / realizaciones
    s.append(k.conn([(228, 244), (228, 300)], color='#4b6d92', width=1.3, dash='6 4', end='open', uid=uid))
    s.append(k.label(236, 276, '«usa»', size=9.2, anchor='start', color='#4b6d92'))

    s.append(k.conn([(238, 520), (238, 448)], color='#0f4c8a', width=1.35, dash='6 4', end='tri', uid=uid))
    s.append(k.label(246, 492, 'implementa', size=9.2, anchor='start', color='#0f4c8a'))

    s.append(k.conn([(428, 580), (560, 580)], color='#4b6d92', width=1.3, dash='6 4', end='open', uid=uid))
    s.append(k.label(494, 571, '«guarda»', size=9.2, color='#4b6d92'))

    s.append(k.conn([(330, 718), (330, 758), (560, 758)], color='#4b6d92', width=1.3, dash='6 4', end='open', uid=uid))
    s.append(k.label(330, 752, '«publica»', size=9.2, anchor='start', color='#4b6d92'))

    s.append(k.conn([(198, 718), (198, 780)], color='#4b6d92', width=1.3, dash='6 4', end='open', uid=uid))

    s.append(k.conn([(880, 590), (842, 590)], color='#0f4c8a', width=1.35, dash='6 4', end='tri', uid=uid))
    s.append(k.conn([(700, 820), (700, 798)], color='#0f4c8a', width=1.35, dash='6 4', end='tri', uid=uid))

    n1, _ = k.note(440, 66, 540, [
        'PA-02: consultarPorCodigo y listar leen con @Cacheable("productos").',
        'PA-02: registrar, actualizar, desactivar y reactivar escriben con',
        '@CacheEvict(allEntries = true): la caché nunca queda desfasada.',
        'PA-01: el servicio depende de interfaces del dominio, nunca de JPA',
        'ni de Kafka; cambiar de broker solo toca el adaptador de salida.',
    ], title='caché y dependencias')
    s.append(n1)

    n2, _ = k.note(880, 706, 280, [
        'Escrituras con @Transactional.',
        'Bloqueo optimista con la columna',
        'version: dos administradores no',
        'pueden pisar el mismo cambio.',
    ], title='transacciones')
    s.append(n2)

    s.append('</svg>')
    return '\n'.join(s)
