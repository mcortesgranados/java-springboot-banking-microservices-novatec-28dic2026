# -*- coding: utf-8 -*-
"""Estados 1 - maquina de estados de Solicitud (SOL-01, SOL-02, COM-02)."""
import stkit as t
import svgkit as k

W, H = 1200, 620


def build(uid='st1'):
    out = [k.svg_open(W, H, uid, 'Diagrama de estados de Solicitud: PENDIENTE, APROBADA y RECHAZADA'), t.defs(uid)]
    out.append(f'<rect x="0" y="0" width="{W}" height="{H}" fill="#ffffff"/>')
    out.append(k.label(40, 32, 'MS Solicitudes · estado de Solicitud (EstadoSolicitud)', size=11.0, color='#0f4c8a', anchor='start', bold=True))
    out.append(k.label(40, 50, 'SOL-01 y SOL-02: nace PENDIENTE o RECHAZADA y solo desde PENDIENTE se aprueba o se rechaza.', size=9.6, anchor='start'))

    # estados
    out.append(t.state(350, 92, 240, 96, 'PENDIENTE', 'espera al asesor o al evento', 'blue'))
    out.append(t.state(830, 94, 220, 92, 'APROBADA', 'final · esFinal() = true', 'green', final=True))
    out.append(t.state(520, 392, 240, 96, 'RECHAZADA', 'final · motivoRechazo ≠ null', 'amber', final=True))

    # pseudostados
    out.append(t.initial(78, 140))
    out.append(t.choice(150, 140))

    # transiciones
    out.append(t.arrow([(87, 140), (136, 140)], uid=uid))
    out.append(t.arrow([(163, 140), (349, 140)], uid=uid))
    out.append(t.arrow([(150, 153), (150, 440), (519, 440)], uid=uid))
    out.append(t.arrow([(590, 140), (829, 140)], uid=uid))
    out.append(t.arrow([(400, 188), (400, 391)], uid=uid))
    out.append(t.arrow([(560, 188), (560, 391)], uid=uid))

    # etiquetas
    out.append(t.tlabel(256, 112, [('crear(datos)', 't'), ('[validar() vacío]', 'g')]))
    out.append(t.tlabel(335, 412, [('crear(datos)', 't'), ('[validar() = motivo]', 'g')]))
    out.append(t.tlabel(710, 112, [('aprobar(asesor)', 't'), ('[revalidación sin motivo]', 'g')]))
    out.append(t.tlabel(388, 274, [('aprobar(asesor)', 't'), ('[la revalidación da motivo]', 'g'), ('/ rechazar(motivo)', 'e')], anchor='end'))
    out.append(t.tlabel(572, 274, [('ProductoDesactivado', 't'), ('[PENDIENTE · esDelProducto(codigo)]', 'g'), ('/ motivo = PRODUCTO_DESACTIVADO', 'e')], anchor='start'))

    # notas
    n1, _ = k.note(24, 520, 368, [
        'Desde APROBADA y RECHAZADA no sale ninguna flecha:',
        'esFinal() = true. aprobar() o rechazar() sobre una cerrada',
        'lanza y el handler responde 409 sin cambiar el estado.',
    ], title='SOL-02 · estados finales')
    out.append(n1)
    n2, _ = k.note(410, 520, 368, [
        'RECHAZADA siempre lleva motivoRechazo, un enum y no texto.',
        'Al crear, validar() da el primero en orden: no existe,',
        'inactivo, moneda o monto. Por evento: PRODUCTO_DESACTIVADO.',
    ], title='SOL-01 · motivo obligatorio')
    out.append(n2)
    n3, _ = k.note(796, 520, 384, [
        'rechazarPendientes(codigo) pasa a RECHAZADA las PENDIENTE',
        'de ese producto, en la misma transacción del eventoId.',
        'Si el broker reenvía, la segunda entrega no cambia nada.',
    ], title='COM-02 · PA-04 · rechazo por evento')
    out.append(n3)

    out.append('</svg>')
    return '\n'.join(out)
