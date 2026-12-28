# -*- coding: utf-8 -*-
"""Estados 3 - circuit breaker de la llamada al catalogo (PA-03, COM-03)."""
import stkit as t
import svgkit as k

W, H = 1200, 700


def build(uid='st3'):
    out = [k.svg_open(W, H, uid, 'Diagrama de estados del circuit breaker: CERRADO, ABIERTO y SEMI_ABIERTO'), t.defs(uid)]
    out.append(f'<rect x="0" y="0" width="{W}" height="{H}" fill="#ffffff"/>')
    out.append(k.label(40, 32, 'MS Solicitudes · circuit breaker de la llamada al catálogo (PA-03)', size=11.0, color='#0f4c8a', anchor='start', bold=True))
    out.append(k.label(40, 50, 'ProductoClienteRest envuelve obtenerProducto(codigo) con un CircuitBreaker que configura ResilienciaConfig; el fallback responde 503.', size=9.6, anchor='start'))

    # estados
    out.append(t.state(305, 182, 250, 96, 'CERRADO', 'pasa la llamada · cuenta resultados', 'green'))
    out.append(t.state(810, 182, 240, 96, 'ABIERTO', 'no llama: fallback 503 directo', 'amber'))
    out.append(t.state(555, 462, 250, 96, 'SEMI_ABIERTO', 'deja pasar llamadas de prueba', 'blue'))

    # pseudostado inicial
    out.append(t.initial(86, 230))
    out.append(t.arrow([(95, 230), (304, 230)], uid=uid))

    # transiciones
    out.append(t.loop(390, 520, 182, 44, uid=uid))
    out.append(t.arrow([(555, 230), (809, 230)], uid=uid))
    out.append(t.loop(880, 990, 182, 44, uid=uid))
    out.append(t.arrow([(900, 278), (900, 510), (806, 510)], uid=uid))
    out.append(t.arrow([(600, 462), (600, 360), (430, 360), (430, 279)], uid=uid))
    out.append(t.arrow([(740, 462), (740, 320), (860, 320), (860, 279)], uid=uid))

    # etiquetas
    out.append(t.tlabel(200, 216, [('arranque', 'p')]))
    out.append(t.tlabel(455, 116, [('llamada terminada', 't'), ('/ se registra éxito o fallo en la ventana', 'e')]))
    out.append(t.tlabel(682, 196, [('[fallos ≥ 50 % en la ventana de 10]', 'g'), ('/ deja de llamar al catálogo', 'e')]))
    out.append(t.tlabel(935, 116, [('llamada recibida', 't'), ('/ fallback 503 sin intentar', 'e')]))
    out.append(t.tlabel(912, 392, [('after(30 s)', 't'), ('/ deja pasar llamadas de prueba', 'e')], anchor='start'))
    out.append(t.tlabel(515, 332, [('3 sondas OK', 't'), ('/ cierra el circuito', 'e')]))
    out.append(t.tlabel(800, 292, [('1 sonda falla', 't'), ('/ reabre 30 s más', 'e')]))

    # notas
    n1, _ = k.note(24, 585, 368, [
        'Fallo: el catálogo no contesta en 2 s, la conexión falla o',
        'responde 5xx. Un 404 es una respuesta correcta: no suma',
        'fallos y se traduce a PRODUCTO_NO_EXISTE (COM-01).',
    ], title='PA-03 · qué cuenta como fallo')
    out.append(n1)
    n2, _ = k.note(410, 585, 368, [
        'Cada llamada: timeout de 2 s y dos reintentos con espera.',
        'La ventana del circuito cuenta llamadas, no intentos: una',
        'llamada que agota los reintentos es un solo fallo.',
    ], title='reintentos dentro de la llamada')
    out.append(n2)
    n3, _ = k.note(796, 585, 384, [
        'Ventana de 10 llamadas, umbral del 50 %, 30 s en ABIERTO y 3',
        'sondas en SEMI_ABIERTO: son parámetros de ResilienciaConfig,',
        'no constantes del código. Se ajustan al SLA del catálogo.',
    ], title='valores de diseño · configurables')
    out.append(n3)

    out.append('</svg>')
    return '\n'.join(out)
