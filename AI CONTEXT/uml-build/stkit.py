# -*- coding: utf-8 -*-
"""Primitivas para diagramas de estados UML: estados, pseudostados, transiciones y etiquetas."""
import sdkit
import svgkit as k

INK = '#20395a'
GUARD = '#0f4c8a'
EFFECT = '#53647a'
STATE_FS = 13.6
SUB_FS = 10.2
LH = 13.4
MONO_W = 0.60

KINDS = {
    'blue':  dict(fill='#eef5fb', border='#8fb4d6', name='#0f3559', sub='#3d5068'),
    'green': dict(fill='#e9f9f2', border='#8ed3ba', name='#065f46', sub='#2f6b57'),
    'amber': dict(fill='#fff7e8', border='#e0b982', name='#8a4a06', sub='#7a5a2a'),
    'slate': dict(fill='#f1f5f9', border='#a8b6c6', name='#334155', sub='#556579'),
}


def defs(uid):
    return sdkit.defs(uid)


def state(x, y, w, h, name, sub=None, kind='blue', final=False):
    """Estado: rectangulo redondeado con el nombre del enum y una linea de apoyo."""
    kk = KINDS[kind]
    out = ['<g class="uml-state">']
    out.append(f'<rect x="{x + 2}" y="{y + 3}" width="{w}" height="{h}" rx="16" fill="#0b2a4a" opacity=".07"/>')
    out.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h:.1f}" rx="16" fill="{kk["fill"]}" stroke="{kk["border"]}" stroke-width="1.3"/>')
    cy = y + h / 2.0
    if sub:
        out.append(f'<text x="{x + w / 2:.1f}" y="{cy - 4:.1f}" text-anchor="middle" font-size="{STATE_FS}" font-weight="700" fill="{kk["name"]}">{k.esc(name)}</text>')
        out.append(f'<text x="{x + w / 2:.1f}" y="{cy + 14:.1f}" text-anchor="middle" font-size="{SUB_FS}" fill="{kk["sub"]}">{k.esc(sub)}</text>')
    else:
        out.append(f'<text x="{x + w / 2:.1f}" y="{cy + 4.8:.1f}" text-anchor="middle" font-size="{STATE_FS}" font-weight="700" fill="{kk["name"]}">{k.esc(name)}</text>')
    if final:
        bx, by = x + w - 24, y + 21
        out.append(f'<circle cx="{bx}" cy="{by}" r="7" fill="#ffffff" stroke="{kk["name"]}" stroke-width="1.2"/>')
        out.append(f'<circle cx="{bx}" cy="{by}" r="3.4" fill="{kk["name"]}"/>')
    out.append('</g>')
    if k.tw(name, STATE_FS, True) > w - 24:
        k.WARNINGS.append(f'state name overflow: {name}')
    if sub and k.tw(sub, SUB_FS) > w - 20:
        k.WARNINGS.append(f'state sub overflow ({len(sub)} chars, w={w}): {name} :: {sub}')
    return ''.join(out)


def initial(cx, cy, r=9.0):
    return f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="#12223a"/>'


def final_mark(cx, cy, r=11.0):
    return (f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="#ffffff" stroke="#12223a" stroke-width="1.4"/>'
            f'<circle cx="{cx}" cy="{cy}" r="{r * 0.55:.1f}" fill="#12223a"/>')


def choice(cx, cy, r=13.0):
    d = f'M{cx},{cy - r} L{cx + r},{cy} L{cx},{cy + r} L{cx - r},{cy} Z'
    return f'<path d="{d}" fill="#ffffff" stroke="#4b6d92" stroke-width="1.3" stroke-linejoin="round"/>'


def arrow(points, uid='st', color='#1f3a56', width=1.55, dash=None, end='a'):
    return k.conn(points, color=color, width=width, dash=dash, end=end, uid=uid)


def loop(x1, x2, y, h, uid='st', color='#1f3a56', width=1.55):
    """Autotransicion: arco por encima del estado (y = borde superior)."""
    d = f'M{x1:.1f},{y:.1f} C{x1:.1f},{y - h:.1f} {x2:.1f},{y - h:.1f} {x2:.1f},{y:.1f}'
    return f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{width}" marker-end="url(#{uid}-a)"/>'


def _lw(text, kind, size):
    f = MONO_W if kind in ('t', 'e') else 0.535
    return len(text) * size * f


def tlabel(x, y, lines, anchor='middle', size=10.0, pad=4.0):
    """Etiqueta de transicion. lines: lista de (texto, tipo).
    tipo: 't' disparador monoespaciado, 'g' guarda, 'e' efecto monoespaciado atenuado, 'p' texto atenuado.
    y es la linea base de la primera linea."""
    n = len(lines)
    wmax = max(_lw(t, kd, size) for t, kd in lines)
    if anchor == 'middle':
        x0 = x - wmax / 2.0 - pad
    elif anchor == 'start':
        x0 = x - pad
    else:
        x0 = x - wmax - pad
    top = y - size + 1.5
    out = [f'<rect x="{x0:.1f}" y="{top:.1f}" width="{wmax + 2 * pad:.1f}" height="{n * LH + 3.5:.1f}" rx="4" fill="#fbfdff" opacity=".94"/>']
    for i, (text, kind) in enumerate(lines):
        by = y + i * LH
        if kind == 't':
            out.append(f'<text x="{x:.1f}" y="{by:.1f}" text-anchor="{anchor}" font-family="{k.MONO}" font-size="{size - 0.3:.1f}" fill="#0f3559">{k.esc(text)}</text>')
        elif kind == 'e':
            out.append(f'<text x="{x:.1f}" y="{by:.1f}" text-anchor="{anchor}" font-family="{k.MONO}" font-size="{size - 0.3:.1f}" fill="{EFFECT}">{k.esc(text)}</text>')
        elif kind == 'g':
            out.append(f'<text x="{x:.1f}" y="{by:.1f}" text-anchor="{anchor}" font-size="{size:.1f}" fill="{GUARD}">{k.esc(text)}</text>')
        else:
            out.append(f'<text x="{x:.1f}" y="{by:.1f}" text-anchor="{anchor}" font-size="{size:.1f}" fill="{EFFECT}">{k.esc(text)}</text>')
    return ''.join(out)
