# -*- coding: utf-8 -*-
"""Primitivas de la vista física: nodos UML (caja con cara superior y lateral), volumenes,
marcos de dispositivo o red y cajas simples para el orden de arranque."""
import arkit as a
import svgkit as k

MONO = k.MONO

# cara, sombra, borde, estereotipo, titulo
PAL = {
    'fe':     ('#eef2f7', '#d5dde8', '#3f4f63', '#4b5b70', '#0f1e2e'),
    'edge':   ('#e9f2fb', '#cbdcf0', '#0b3d70', '#1c4f86', '#08243f'),
    'svc':    ('#eaf3fd', '#d0e2f6', '#0f4c8a', '#14538f', '#08243f'),
    'db':     ('#ecfaf6', '#cdeee4', '#0f766e', '#0b5f58', '#083a35'),
    'broker': ('#fff7ea', '#f6e0bd', '#a15c07', '#8a4a06', '#5c3305'),
    'vol':    ('#f1f5f9', '#e2e8f0', '#64748b', '#64748b', '#334155'),
}


def mw(s, size):
    return len(s) * size * 0.60


def node(x, y, w, title, stereo, lines=(), kind='svc'):
    """Nodo UML: rectangulo con cara superior y lateral en perspectiva. Devuelve (svg, alto total)."""
    face, shade, border, sc, tc = PAL[kind]
    off = 9.0
    n = len(lines)
    hf = 46.0 + (n * 14.2 + 10.0 if n else 0.0)
    y0 = y + off
    out = ['<g class="uml-node">']
    out.append(f'<rect x="{x + 3}" y="{y0 + 4}" width="{w}" height="{hf:.1f}" fill="#0b2a4a" opacity=".06"/>')
    out.append(f'<path d="M{x},{y0} L{x + off},{y} L{x + w + off},{y} L{x + w},{y0} Z" fill="{shade}" stroke="{border}" stroke-width="1.1" stroke-linejoin="round"/>')
    out.append(f'<path d="M{x + w},{y0} L{x + w + off},{y} L{x + w + off},{y + hf:.1f} L{x + w},{y0 + hf:.1f} Z" fill="{shade}" stroke="{border}" stroke-width="1.1" stroke-linejoin="round"/>')
    out.append(f'<rect x="{x}" y="{y0:.1f}" width="{w}" height="{hf:.1f}" fill="{face}" stroke="{border}" stroke-width="1.2"/>')
    out.append(f'<text x="{x + 12}" y="{y0 + 15:.1f}" font-size="8.2" font-weight="700" letter-spacing=".08em" fill="{sc}">{k.esc(stereo)}</text>')
    out.append(f'<text x="{x + 12}" y="{y0 + 32.5:.1f}" font-size="13.2" font-weight="700" fill="{tc}">{k.esc(title)}</text>')
    out.append(f'<line x1="{x + 12}" y1="{y0 + 40.5:.1f}" x2="{x + w - 12}" y2="{y0 + 40.5:.1f}" stroke="{border}" stroke-opacity=".3" stroke-width="1"/>')
    if k.tw(title, 13.2, True) > w - 24:
        k.WARNINGS.append(f'dep title overflow: {title}')
    by = y0 + 55.0
    for ln in lines:
        out.append(f'<text x="{x + 12}" y="{by:.1f}" font-family="{MONO}" font-size="9.6" fill="#1f3a56">{k.esc(ln)}</text>')
        if mw(ln, 9.6) > w - 24:
            k.WARNINGS.append(f'dep line overflow: {title} :: {ln}')
        by += 14.2
    out.append('</g>')
    return ''.join(out), off + hf


def volume(x, y, w, name, h=48.0):
    """Cilindro pequeno de volumen Docker."""
    face, shade, edge, sc, tc = PAL['vol']
    ry = 7.0
    cx = x + w / 2.0
    out = ['<g class="uml-vol">']
    out.append(f'<path d="M{x},{y + ry:.1f} V{y + h - ry:.1f} A{w / 2:.1f},{ry} 0 0 0 {x + w},{y + h - ry:.1f} V{y + ry:.1f} Z" fill="{face}" stroke="{edge}" stroke-width="1.15"/>')
    out.append(f'<ellipse cx="{cx:.1f}" cy="{y + ry:.1f}" rx="{w / 2:.1f}" ry="{ry}" fill="{shade}" stroke="{edge}" stroke-width="1.15"/>')
    out.append(f'<text x="{cx:.1f}" y="{y + 21.0:.1f}" text-anchor="middle" font-size="7.4" font-weight="700" letter-spacing=".08em" fill="{sc}">«volume»</text>')
    out.append(f'<text x="{cx:.1f}" y="{y + 35.0:.1f}" text-anchor="middle" font-family="{MONO}" font-size="9.4" font-weight="700" fill="{tc}">{k.esc(name)}</text>')
    if mw(name, 9.4) > w - 16:
        k.WARNINGS.append(f'dep volume overflow: {name}')
    out.append('</g>')
    return ''.join(out)


def frame(x, y, w, h, tag, label, right=None, fill='#f8fbff', border='#8aa0b8', dash=None, rx=14, strong=False):
    """Marco de dispositivo o de red: rectangulo redondeado con etiqueta arriba a la izquierda."""
    out = [f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}" stroke="{border}" stroke-width="{1.5 if strong else 1.15}"' + (f' stroke-dasharray="{dash}"' if dash else '') + '/>']
    tx = x + 18
    out.append(f'<text x="{tx}" y="{y + 22}" font-size="8.4" font-weight="800" letter-spacing=".08em" fill="#4b5b70">{k.esc(tag)}</text>')
    out.append(f'<text x="{tx + k.tw(tag, 8.4, True) + 9:.1f}" y="{y + 22}" font-size="11.0" font-weight="700" fill="#12223a">{k.esc(label)}</text>')
    if right:
        out.append(f'<text x="{x + w - 18}" y="{y + 22}" text-anchor="end" font-family="{MONO}" font-size="8.8" font-weight="700" fill="#53647a">{k.esc(right)}</text>')
    if k.tw(label, 11.0, True) + k.tw(tag, 8.4, True) + (k.tw(right, 8.8, True) * 1.05 if right else 0) + 80 > w:
        k.WARNINGS.append(f'dep frame overflow: {label}')
    return ''.join(out)


def sbox(x, y, w, title, lines, kind='svc', h=66.0):
    """Caja simple para el diagrama de arranque: titulo y hasta dos lineas mono."""
    face, shade, border, sc, tc = PAL[kind]
    out = ['<g class="uml-sbox">']
    out.append(f'<rect x="{x + 2}" y="{y + 3}" width="{w}" height="{h:.1f}" rx="9" fill="#0b2a4a" opacity=".06"/>')
    out.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h:.1f}" rx="9" fill="{face}" stroke="{border}" stroke-width="1.2"/>')
    out.append(f'<rect x="{x}" y="{y}" width="4" height="{h:.1f}" rx="2" fill="{border}"/>')
    out.append(f'<text x="{x + 15}" y="{y + 20.5:.1f}" font-size="12.2" font-weight="700" fill="{tc}">{k.esc(title)}</text>')
    if k.tw(title, 12.2, True) > w - 26:
        k.WARNINGS.append(f'dep sbox title overflow: {title}')
    by = y + 37.0
    for ln in lines:
        out.append(f'<text x="{x + 15}" y="{by:.1f}" font-family="{MONO}" font-size="8.8" fill="#1f3a56">{k.esc(ln)}</text>')
        if mw(ln, 8.8) > w - 26:
            k.WARNINGS.append(f'dep sbox line overflow: {title} :: {ln}')
        by += 13.0
    out.append('</g>')
    return ''.join(out)


def arrow(points, uid='dp', color='#1f3a56', width=1.55, dash=None, end='a'):
    return a.arrow(points, uid=uid, color=color, width=width, dash=dash, end=end)


def lab(x, y, text, size=8.6, anchor='middle', color='#3d5068', mono=True, bold=False):
    return a.lab(x, y, text, size=size, anchor=anchor, color=color, mono=mono, bold=bold)
