# -*- coding: utf-8 -*-
"""Diagrama de clases 5 — componentes transversales (PA)."""
import svgkit as k

W, H = 1180, 852
C1, C2, C3, CW = 40, 420, 800, 340


def build(uid='cd5'):
    s = [k.svg_open(W, H, uid, 'Componentes transversales: seguridad, correlación, caché, resiliencia, idempotencia y gateway'), k.defs(uid)]
    s.append(f'<rect x="0" y="0" width="{W}" height="{H}" fill="#ffffff"/>')
    s.append(k.label(40, 34, 'Componentes transversales de los dos microservicios (puntos adicionales PA-02 … PA-07)', size=11.0, color='#0f4c8a', anchor='start', bold=True))
    s.append(k.label(40, 56, 'SEGURIDAD · PA-06', size=8.8, color='#0f4c8a', anchor='start', bold=True))

    b, _ = k.cbox(C1, 70, CW, 'SeguridadConfig', 'infra', 'configuración', uid=uid,
                  methods=['+ securityFilterChain(http): SecurityFilterChain', '+ jwtAuthenticationConverter()'])
    s.append(b)
    b, _ = k.cbox(C2, 70, CW, 'JwtAuthenticationFilter', 'adapter', 'filtro servlet', uid=uid,
                  attrs=['- decoder: JwtDecoder', '- rutasPublicas: List<String>'],
                  methods=['+ doFilterInterno(req, res, chain): void'])
    s.append(b)
    b, _ = k.cbox(C3, 70, CW, 'RolUsuario', 'enum', 'enumeración', uid=uid,
                  attrs=['ADMINISTRADOR', 'ASESOR', 'CLIENTE'], methods=['+ autoridad(): String'])
    s.append(b)

    b, _ = k.cbox(C1, 250, CW, 'CorrelationIdFilter', 'adapter', 'filtro servlet', uid=uid,
                  attrs=['- HEADER: "X-Correlation-Id"'],
                  methods=['+ doFilterInterno(req, res, chain): void', '- resolverId(req): String'])
    s.append(b)
    b, _ = k.cbox(C2, 250, CW, 'CorrelationIdInterceptor', 'adapter', 'interceptor de salida', uid=uid,
                  methods=['+ interceptar(peticion, cuerpo, ejecucion): byte[]'])
    s.append(b)
    b, _ = k.cbox(C3, 250, CW, 'CacheConfig', 'infra', 'configuración', uid=uid,
                  attrs=['- ttl: Duration = 10 min'],
                  methods=['+ cacheManager(): CaffeineCacheManager'])
    s.append(b)

    b, _ = k.cbox(C1, 430, CW, 'ResilienciaConfig', 'infra', 'configuración', uid=uid,
                  methods=['+ circuitBreakerFactory()', '+ retryRegistry(): RetryRegistry'])
    s.append(b)
    b, _ = k.cbox(C2, 430, CW, 'ProductoClienteRest', 'adapter', 'adaptador de salida · REST', uid=uid,
                  attrs=['- restClient: RestClient', '- cbFactory: CircuitBreakerFactory'],
                  methods=['+ obtenerProducto(codigo): Producto', '- fallback(codigo, ex): Producto'])
    s.append(b)
    n, _ = k.note(C3, 430, CW, [
        '@EnableCaching en CacheConfig.',
        '@Cacheable("productos") en consultas y',
        '@CacheEvict(allEntries = true) en altas,',
        'cambios, bajas y reactivaciones.',
        'TTL de 10 min como red de seguridad.',
    ], title='caché (PA-02)')
    s.append(n)

    b, _ = k.cbox(C1, 620, CW, 'RutasGateway', 'infra', 'configuración · YAML', uid=uid,
                  attrs=['- /api/productos/** → ms-productos', '- /api/solicitudes/** → ms-solicitudes',
                         '- filtro: JwtGlobalFilter (valida el token)'])
    s.append(b)
    b, _ = k.cbox(C2, 620, CW, 'IdempotenciaStore', 'infra', 'componente de aplicación', uid=uid,
                  attrs=['- repositorio: EventoProcesadoRepository'],
                  methods=['+ procesarUnaVez(eventoId, accion): boolean'])
    s.append(b)
    b, _ = k.cbox(C3, 620, CW, 'EventoProcesado', 'entity', 'entidad JPA', uid=uid,
                  attrs=['- eventoId: UUID «PK»', '- productoId: UUID', '- procesadoEn: Instant'])
    s.append(b)

    # dependencias
    s.append(k.conn([(380, 108), (420, 108)], color='#4b6d92', width=1.3, dash='6 4', end='open', uid=uid))

    s.append(k.conn([(760, 118), (800, 130)], color='#4b6d92', width=1.3, dash='6 4', end='open', uid=uid))
    s.append(k.conn([(380, 548), (420, 548)], color='#4b6d92', width=1.3, dash='6 4', end='open', uid=uid))
    s.append(k.conn([(590, 344), (590, 430)], color='#4b6d92', width=1.3, dash='6 4', end='open', uid=uid))
    s.append(k.label(598, 392, '«añade cabecera»', size=9.0, anchor='start', color='#4b6d92'))
    s.append(k.conn([(760, 680), (800, 680)], color='#4b6d92', width=1.3, dash='6 4', end='open', uid=uid))

    s.append(k.legend(40, 768, 560, [
        ('dash', 'Dependencia: un componente usa o decora a otro'),
        ('flag', 'Nota de decisión (PA-xx)'),
    ]))
    s.append('</svg>')
    return '\n'.join(s)
