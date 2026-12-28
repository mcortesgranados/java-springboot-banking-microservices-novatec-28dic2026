# -*- coding: utf-8 -*-
"""Estados 2 - maquina de estados de Producto (PRD-01, PRD-04, PRD-05, RN-04)."""
import stkit as t
import svgkit as k

W, H = 1200, 650


def build(uid='st2'):
    out = [k.svg_open(W, H, uid, 'Diagrama de estados de Producto: ACTIVO e INACTIVO'), t.defs(uid)]
    out.append(f'<rect x="0" y="0" width="{W}" height="{H}" fill="#ffffff"/>')
    out.append(k.label(40, 32, 'MS Productos · estado de Producto (EstadoProducto)', size=11.0, color='#0f4c8a', anchor='start', bold=True))
    out.append(k.label(40, 50, 'PRD-05 y RN-04: desactivar no borra la fila y un producto INACTIVO no se actualiza hasta que se reactive.', size=9.6, anchor='start'))

    # estados
    out.append(t.state(335, 142, 270, 96, 'ACTIVO', 'en la app · admite actualizar()', 'green'))
    out.append(t.state(335, 422, 270, 96, 'INACTIVO', 'oculto en la app · no admite actualizar()', 'slate'))

    # pseudostados
    out.append(t.initial(78, 190))
    out.append(t.choice(150, 190))

    # transiciones
    out.append(t.arrow([(87, 190), (136, 190)], uid=uid))
    out.append(t.arrow([(163, 190), (334, 190)], uid=uid))
    out.append(t.arrow([(150, 203), (150, 470), (334, 470)], uid=uid))
    out.append(t.loop(410, 500, 142, 44, uid=uid))
    out.append(t.arrow([(580, 238), (580, 421)], uid=uid))
    out.append(t.arrow([(360, 421), (360, 239)], uid=uid))

    # etiquetas
    out.append(t.tlabel(249, 162, [('registrar(datos)', 't'), ('[estado = ACTIVO]', 'g')]))
    out.append(t.tlabel(242, 442, [('registrar(datos)', 't'), ('[estado = INACTIVO]', 'g')]))
    out.append(t.tlabel(455, 84, [('actualizar(datos)', 't'), ('[validarActualizable() OK] · @CacheEvict', 'e')]))
    out.append(t.tlabel(592, 280, [('desactivar()', 't'), ('/ publica ProductoDesactivado', 'e'), ('@CacheEvict(allEntries = true)', 'e')], anchor='start'))
    out.append(t.tlabel(348, 340, [('reactivar()', 't'), ('/ vuelve a admitir actualizar()', 'e')], anchor='end'))

    # notas
    n1, _ = k.note(24, 552, 368, [
        'Desactivar no borra la fila: pasa a INACTIVO y el producto',
        'deja de aparecer en la app. El código sigue ocupado y puede',
        'volver a ACTIVO con reactivar().',
    ], title='PRD-05 · desactivar no borra')
    out.append(n1)
    n2, _ = k.note(410, 552, 368, [
        'desactivar() publica ProductoDesactivado tras el commit;',
        'actualizar() y reactivar() no publican evento. Las cuatro',
        'escrituras vacían la caché: @CacheEvict(allEntries = true).',
    ], title='COM-02 · PA-02 · evento y caché')
    out.append(n2)
    n3, _ = k.note(796, 552, 384, [
        'Un producto inactivo no se actualiza hasta reactivarse:',
        'validarActualizable() lanza y el handler responde 409. La',
        'vuelta a ACTIVO es reactivar(): el caso UC-06 de RN-04.',
    ], title='RN-04 · UC-06 · inactivo no se actualiza')
    out.append(n3)

    out.append('</svg>')
    return '\n'.join(out)
