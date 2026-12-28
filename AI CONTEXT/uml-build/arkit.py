# -*- coding: utf-8 -*-
"""Primitivas para los diagramas de arquitectura: cajas de componente o contenedor, cilindros de
base de datos y broker, tarjetas, tarjeta de codigo, flechas y etiquetas con fondo."""
import svgkit as k
import sdkit

MONO = k.MONO
INK = '#0f3559'
MUTED = '#6b7f95'
BODY_FS = 10.0
BODY_LH = 14.2

DBK = {
    'db':     ('#f2fbf8', '#d5f0e8', '#0f766e', '#0b4f49', '#3f7a72'),
    'broker': ('#fff8ec', '#fbe6c4', '#a15c07', '#7a3f05', '#8a6a3d'),
}


def defs(uid):
    return sdkit.defs(uid)


def mw(s, size):
    return len(s) * size * 0.60


def _hdr(kind, uid):
    if kind == 'edge':
        return f'url(#{uid}-gent)', '#a5f3fc', '#0b3d70'
    if kind == 'svc':
        return f'url(#{uid}-gsvc)', '#bfe0ff', '#0f4c8a'
    if kind == 'fe':
        return '#3f4f63', '#cfe0ee', '#a8b6c6'
    return '#475569', '#dbe4ee', '#c8d3e0'


def box(x, y, w, title, stereo=None, lines=(), kind='svc', port=None, uid='ar'):
    """Caja de componente o contenedor: cabecera de color (estereotipo y nombre), puerto opcional
    como pildora a la derecha y cuerpo con lineas monoespaciadas."""
    fill, sub, border = _hdr(kind, uid)
    hh = 40.0 if stereo else 31.0
    n = len(lines)
    bh = (10.0 + n * BODY_LH + 8.0) if n else 0.0
    h = hh + bh
    out = ['<g class="uml-comp">']
    out.append(f'<rect x="{x + 2}" y="{y + 3}" width="{w}" height="{h:.1f}" rx="9" fill="#0b2a4a" opacity=".07"/>')
    out.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h:.1f}" rx="9" fill="#ffffff" stroke="{border}" stroke-width="1.15"/>')
    out.append(f'<path d="M{x + 9},{y} H{x + w - 9} A9,9 0 0 1 {x + w},{y + 9} V{y + hh:.1f} H{x} V{y + 9} A9,9 0 0 1 {x + 9},{y} Z" fill="{fill}"/>')
    tx = x + 13
    if stereo:
        out.append(f'<text x="{tx}" y="{y + 14.6:.1f}" font-size="8.4" font-weight="700" letter-spacing=".09em" fill="{sub}">{k.esc(stereo)}</text>')
        out.append(f'<text x="{tx}" y="{y + 32.2:.1f}" font-size="13.4" font-weight="700" fill="#ffffff">{k.esc(title)}</text>')
    else:
        out.append(f'<text x="{tx}" y="{y + 21.6:.1f}" font-size="13.0" font-weight="700" fill="#ffffff">{k.esc(title)}</text>')
    if k.tw(title, 13.4, True) * 1.06 + (mw(port, 9.0) + 34 if port else 0) + 24 > w:
        k.WARNINGS.append(f'ar title overflow: {title}')
    if stereo and k.tw(stereo.upper(), 8.4, True) * 1.12 > w - 24:
        k.WARNINGS.append(f'ar stereo overflow: {stereo}')
    if port:
        pw = mw(port, 9.0) + 18
        px = x + w - pw - 8
        py = y + (hh - 17.0) / 2.0
        out.append(f'<rect x="{px:.1f}" y="{py:.1f}" width="{pw:.1f}" height="17" rx="8.5" fill="#ffffff" fill-opacity=".16" stroke="#ffffff" stroke-opacity=".55" stroke-width="1"/>')
        out.append(f'<text x="{px + pw / 2:.1f}" y="{py + 12.0:.1f}" text-anchor="middle" font-family="{MONO}" font-size="9.0" font-weight="700" fill="#ffffff">{k.esc(port)}</text>')
    by = y + hh + 18.0
    for ln in lines:
        out.append(f'<text x="{x + 12}" y="{by:.1f}" font-family="{MONO}" font-size="{BODY_FS}" fill="#1f3a56">{k.esc(ln)}</text>')
        if mw(ln, BODY_FS) > w - 24:
            k.WARNINGS.append(f'ar line overflow: {title} :: {ln}')
        by += BODY_LH
    out.append('</g>')
    return ''.join(out), h


def db(x, y, w, title, sub=None, kind='db', h=None):
    """Cilindro de base de datos o de broker."""
    body, top, edge, tc, sc = DBK[kind]
    ry = 9.5
    if h is None:
        h = 52.0 if not sub else 66.0
    cx = x + w / 2.0
    out = ['<g class="uml-store">']
    out.append(f'<rect x="{x + 2}" y="{y + 3}" width="{w}" height="{h:.1f}" rx="{ry}" fill="#0b2a4a" opacity=".07"/>')
    out.append(f'<path d="M{x},{y + ry:.1f} V{y + h - ry:.1f} A{w / 2:.1f},{ry} 0 0 0 {x + w},{y + h - ry:.1f} V{y + ry:.1f} Z" fill="{body}" stroke="{edge}" stroke-width="1.2"/>')
    out.append(f'<ellipse cx="{cx:.1f}" cy="{y + ry:.1f}" rx="{w / 2:.1f}" ry="{ry}" fill="{top}" stroke="{edge}" stroke-width="1.2"/>')
    content = 11.5 + (13.5 if sub else 0)
    inner = (h - 2 * ry)
    ty = y + ry + (inner - content) / 2.0 + 11.4
    out.append(f'<text x="{cx:.1f}" y="{ty:.1f}" text-anchor="middle" font-size="11.8" font-weight="700" fill="{tc}">{k.esc(title)}</text>')
    if k.tw(title, 11.8, True) > w - 18:
        k.WARNINGS.append(f'ar db title overflow: {title}')
    if sub:
        out.append(f'<text x="{cx:.1f}" y="{ty + 13.6:.1f}" text-anchor="middle" font-family="{MONO}" font-size="8.6" fill="{sc}">{k.esc(sub)}</text>')
        if mw(sub, 8.6) > w - 18:
            k.WARNINGS.append(f'ar db sub overflow: {sub}')
    out.append('</g>')
    return ''.join(out), h


def arrow(points, uid='ar', color='#1f3a56', width=1.55, dash=None, end='b', start=None):
    return k.conn(points, color=color, width=width, dash=dash, end=end, start=start, uid=uid)


def lab(x, y, text, size=9.2, anchor='middle', color='#3d5068', mono=False, bold=False, bg='#ffffff', padx=5):
    wtx = mw(text, size) if mono else k.tw(text, size, bold)
    out = ''
    if bg:
        if anchor == 'middle':
            x0 = x - wtx / 2.0 - padx
        elif anchor == 'end':
            x0 = x - wtx - padx
        else:
            x0 = x - padx
        out = f'<rect x="{x0:.1f}" y="{y - size - 1.5:.1f}" width="{wtx + 2 * padx:.1f}" height="{size + 5.2:.1f}" rx="4" fill="{bg}"/>'
    txt = f'<text x="{x:.1f}" y="{y:.1f}" text-anchor="{anchor}" font-size="{size}" fill="{color}"' + (' font-weight="700"' if bold else '') + (' font-family="' + MONO + '"' if mono else '') + f'>{k.esc(text)}</text>'
    return out + txt


def card(x, y, w, h, title, right=None):
    out = [f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="14" fill="#fbfdff" stroke="#c3d4e6" stroke-width="1.3"/>']
    out.append(f'<text x="{x + 20}" y="{y + 25}" font-size="10.2" font-weight="800" letter-spacing=".07em" fill="#0f4c8a">{k.esc(title)}</text>')
    if right:
        out.append(f'<text x="{x + w - 20}" y="{y + 25}" text-anchor="end" font-family="{MONO}" font-size="8.8" font-weight="700" letter-spacing=".04em" fill="#6b7f95">{k.esc(right)}</text>')
    if k.tw(title.upper(), 10.2, True) * 1.12 > w - 200:
        k.WARNINGS.append(f'ar card title overflow: {title}')
    return ''.join(out)


def code(x, y, w, title, lines):
    """Tarjeta de codigo oscura con titulo y lineas monoespaciadas."""
    h = 27.0 + len(lines) * 13.4 + 9.0
    out = [f'<rect x="{x}" y="{y}" width="{w}" height="{h:.1f}" rx="10" fill="#0b2a4a"/>']
    out.append(f'<text x="{x + 12}" y="{y + 16:.1f}" font-size="8.2" font-weight="700" letter-spacing=".08em" fill="#7cc4e8">{k.esc(title)}</text>')
    by = y + 33.0
    for ln in lines:
        out.append(f'<text x="{x + 12}" y="{by:.1f}" font-family="{MONO}" font-size="9.0" fill="#dbeafe">{k.esc(ln)}</text>')
        if mw(ln, 9.0) > w - 22:
            k.WARNINGS.append(f'ar code overflow: {ln}')
        by += 13.4
    return ''.join(out), h


def legend_row(x, y, items, size=9.6):
    """Leyenda horizontal de chips de color: items = [(color, texto), ...]."""
    out = []
    cx = x
    for color, text in items:
        out.append(f'<rect x="{cx:.1f}" y="{y - 9:.1f}" width="11" height="11" rx="3" fill="{color}"/>')
        out.append(f'<text x="{cx + 17:.1f}" y="{y:.1f}" font-size="{size}" fill="#3d5068">{k.esc(text)}</text>')
        cx += 17 + k.tw(text, size) + 22
    return ''.join(out), cx - x


PK = {
    'domain':         ('#f4fbf9', '#0f766e', '#0b5f58'),
    'application':    ('#f3f8fd', '#0f4c8a', '#14538f'),
    'infrastructure': ('#f6f8fb', '#3f4f63', '#33414f'),
}


def chip(x, y, text, size=9.0, pad=9, h=20):
    """Ficha pequena con un nombre en monoespaciada. Devuelve (svg, ancho)."""
    w = mw(text, size) + 2 * pad
    out = f'<rect x="{x:.1f}" y="{y}" width="{w:.1f}" height="{h}" rx="6" fill="#ffffff" stroke="#c7d6e6" stroke-width="1"/>'
    out += f'<text x="{x + pad:.1f}" y="{y + h - 6.4:.1f}" font-family="{MONO}" font-size="{size}" fill="#1f3a56">{k.esc(text)}</text>'
    return out, w


def layer(x, y, w, h, title, sub, chips, kind='domain'):
    """Caja de capa o paquete: nombre, ruta completa y fichas con lo que contiene."""
    fill, border, tc = PK[kind]
    out = [f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="12" fill="{fill}" stroke="{border}" stroke-width="1.25"/>']
    out.append(f'<text x="{x + 16}" y="{y + 23}" font-size="12.6" font-weight="700" fill="{tc}">{k.esc(title)}</text>')
    out.append(f'<text x="{x + 16}" y="{y + 39}" font-family="{MONO}" font-size="8.4" fill="#6b7f95">{k.esc(sub)}</text>')
    cx = x + 16
    for c in chips:
        svg, cw = chip(cx, y + 50, c)
        out.append(svg)
        cx += cw + 7
    if cx - 7 > x + w - 14:
        k.WARNINGS.append(f'ar layer chips overflow: {title}')
    return ''.join(out)
