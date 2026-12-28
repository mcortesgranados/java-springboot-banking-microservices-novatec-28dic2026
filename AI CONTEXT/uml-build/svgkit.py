# -*- coding: utf-8 -*-
"""Minimal SVG helpers for UML-ish diagrams (class boxes, use-case ellipses, relations)."""
import html
import math

LH = 18.0           # line height inside compartments
FS = 11.6           # body font size
FS_NAME = 13.4
HFS = 1.32          # height factor

INK = "#12223a"
MUTED = "#53647a"
LINE = "#4b6d92"
BLUE = "#0f4c8a"

FONT = "'Segoe UI',system-ui,-apple-system,sans-serif"
MONO = "'Cascadia Mono','SFMono-Regular',Consolas,monospace"

KINDS = {
    'entity':  dict(fill='#0b3d70', grad=True, name='#ffffff', stereo='#a5f3fc', border='#9fb6d0'),
    'vo':      dict(fill='#0f766e', name='#ffffff', stereo='#ccfbf1', border='#8fcfc7'),
    'service': dict(fill='#0f4c8a', name='#ffffff', stereo='#bfe0ff', border='#9fb6d0'),
    'adapter': dict(fill='#3f4f63', name='#ffffff', stereo='#cfe0ee', border='#a8b6c6'),
    'infra':   dict(fill='#a15c07', name='#ffffff', stereo='#fde3bd', border='#e0b982'),
    'enum':    dict(fill='#e9f9f2', name='#065f46', stereo='#047857', border='#8ed3ba'),
    'port':    dict(fill='#e8f2fb', name='#0f4c8a', stereo='#3b82c4', border='#8fb4d6'),
    'dto':     dict(fill='#eef2f7', name='#334155', stereo='#64748b', border='#b6c2d1'),
}

WARNINGS = []


def esc(s):
    return html.escape(str(s), quote=True)


def tw(s, size, bold=False):
    """Rough text width estimate for Segoe UI."""
    f = 0.585 if bold else 0.535
    return len(s) * size * f


def svg_open(w, h, uid, title):
    return (f'<svg class="uml__svg" viewBox="0 0 {w} {h}" role="img" aria-label="{esc(title)}" '
            f'xmlns="http://www.w3.org/2000/svg" font-family="{FONT}" shape-rendering="geometricPrecision">')


def defs(uid):
    return f'''<defs>
<linearGradient id="{uid}-gent" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#0a3565"/><stop offset="1" stop-color="#11608f"/></linearGradient>
<linearGradient id="{uid}-gsvc" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#0f4c8a"/><stop offset="1" stop-color="#1565a8"/></linearGradient>
<marker id="{uid}-open" viewBox="0 0 10 10" refX="8.6" refY="5" markerWidth="6.4" markerHeight="6.4" orient="auto-start-reverse"><path d="M1.4,1.2 L9,5 L1.4,8.8" fill="none" stroke="#4b6d92" stroke-width="1.5" stroke-linejoin="round"/></marker>
<marker id="{uid}-openblue" viewBox="0 0 10 10" refX="8.6" refY="5" markerWidth="6.4" markerHeight="6.4" orient="auto-start-reverse"><path d="M1.4,1.2 L9,5 L1.4,8.8" fill="none" stroke="#0f4c8a" stroke-width="1.5" stroke-linejoin="round"/></marker>
<marker id="{uid}-openamber" viewBox="0 0 10 10" refX="8.6" refY="5" markerWidth="6.4" markerHeight="6.4" orient="auto-start-reverse"><path d="M1.4,1.2 L9,5 L1.4,8.8" fill="none" stroke="#b45309" stroke-width="1.5" stroke-linejoin="round"/></marker>
<marker id="{uid}-tri" viewBox="0 0 12 12" refX="11" refY="6" markerWidth="10.5" markerHeight="10.5" orient="auto-start-reverse"><path d="M1.2,1 L11,6 L1.2,11 Z" fill="#ffffff" stroke="#0f4c8a" stroke-width="1.25" stroke-linejoin="round"/></marker>
<marker id="{uid}-dia" viewBox="0 0 12 12" refX="0" refY="6" markerWidth="8.4" markerHeight="8.4" orient="auto"><path d="M0,6 L5,1.4 L10,6 L5,10.6 Z" fill="#0f4c8a" stroke="#0f4c8a" stroke-width="1"/></marker>
<marker id="{uid}-diaopen" viewBox="0 0 12 12" refX="0" refY="6" markerWidth="9" markerHeight="9" orient="auto"><path d="M0,6 L5,1.4 L10,6 L5,10.6 Z" fill="#ffffff" stroke="#4b6d92" stroke-width="1.2"/></marker>
</defs>'''


# ---------------------------------------------------------------- class boxes
def cbox(x, y, w, name, kind='entity', stereo=None, attrs=(), methods=(), uid='d'):
    k = KINDS[kind]
    hh = 44.0 if stereo else 32.0
    ha = len(attrs) * LH + 14.0 if attrs else 0.0
    hm = len(methods) * LH + 14.0 if methods else 0.0
    if not attrs and not methods:
        h = hh + 4
    else:
        h = hh + ha + hm + (4 if not methods else 0)

    fill = f'url(#{uid}-gent)' if kind == 'entity' else (f'url(#{uid}-gsvc)' if kind == 'service' else k['fill'])

    out = ['<g class="uml-class">']
    # shadow
    out.append(f'<rect x="{x+2}" y="{y+3}" width="{w}" height="{h:.1f}" rx="7" fill="#0b2a4a" opacity=".08"/>')
    out.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h:.1f}" rx="7" fill="#ffffff" stroke="{k["border"]}" stroke-width="1.1"/>')
    # header (rounded top only)
    out.append(f'<path d="M{x+7},{y} H{x+w-7} A7,7 0 0 1 {x+w},{y+7} V{y+hh:.1f} H{x} V{y+7} A7,7 0 0 1 {x+7},{y} Z" fill="{fill}"/>')
    if stereo:
        out.append(f'<text x="{x+w/2:.1f}" y="{y+16:.1f}" text-anchor="middle" font-size="8.6" font-weight="700" letter-spacing=".09em" fill="{k["stereo"]}">{esc(stereo).upper()}</text>')
        out.append(f'<text x="{x+w/2:.1f}" y="{y+34.5:.1f}" text-anchor="middle" font-size="{FS_NAME}" font-weight="700" fill="{k["name"]}">{esc(name)}</text>')
    else:
        out.append(f'<text x="{x+w/2:.1f}" y="{y+21.5:.1f}" text-anchor="middle" font-size="{FS_NAME}" font-weight="700" fill="{k["name"]}">{esc(name)}</text>')

    cy = y + hh
    if attrs:
        out.append(f'<line x1="{x}" y1="{cy:.1f}" x2="{x+w}" y2="{cy:.1f}" stroke="{k["border"]}" stroke-width="1"/>')
        cy += 15.5
        for a in attrs:
            out.append(_member(x + 10, cy, a, '#3d5068', '#7c8fa5'))
            cy += LH
        cy += 2
        if methods:
            out.append(f'<line x1="{x}" y1="{cy:.1f}" x2="{x+w}" y2="{cy:.1f}" stroke="#e3ebf4" stroke-width="1"/>')
            cy += 1
    if methods:
        cy += 14.5
        for m in methods:
            out.append(_member(x + 10, cy, m, '#0f3559', '#5b7f9f'))
            cy += LH
    out.append('</g>')
    # width warnings
    if stereo and tw(stereo.upper(), 8.6, True) * 1.07 > w - 12:
        WARNINGS.append(f'stereo overflow: {name} :: {stereo}')
    if tw(name, FS_NAME, True) > w - 14:
        WARNINGS.append(f'name overflow: {name}')
    for a in list(attrs) + list(methods):
        if tw(a, FS, False) > w - 16:
            WARNINGS.append(f'line overflow ({len(a)} chars, w={w}): {name} :: {a}')
    return ''.join(out), h


def _member(x, y, s, c_main, c_type):
    if ':' in s:
        head, tail = s.split(':', 1)
        return (f'<text x="{x:.1f}" y="{y:.1f}" font-size="{FS}" fill="{c_main}">'
                f'<tspan font-family="{MONO}" font-size="{FS-0.6}">{esc(head)}</tspan>'
                f'<tspan fill="{c_type}" font-family="{MONO}" font-size="{FS-0.4}">:{esc(tail)}</tspan></text>')
    return f'<text x="{x:.1f}" y="{y:.1f}" font-size="{FS}" fill="{c_main}" font-family="{MONO}">{esc(s)}</text>'


# ---------------------------------------------------------------- use case
def usecase(cx, cy, rx, ry, uc_id, lines, kind='main'):
    if kind == 'include':
        fill, stroke, dash = '#f8fbff', '#7fa8c9', ' stroke-dasharray="5 3"'
        idc, txtc = '#3b82c4', '#274a6b'
    elif kind == 'extend':
        fill, stroke, dash = '#fffaf0', '#d9a441', ' stroke-dasharray="5 3"'
        idc, txtc = '#b45309', '#6b4a12'
    elif kind == 'support':
        fill, stroke, dash = '#f4f7fb', '#9db4cc', ''
        idc, txtc = '#0f4c8a', '#20395a'
    else:
        fill, stroke, dash = '#ffffff', '#0f4c8a', ''
        idc, txtc = '#0f4c8a', '#12223a'
    out = [f'<ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}" fill="{fill}" stroke="{stroke}" stroke-width="1.25"{dash}/>']
    n = len(lines)
    out.append(f'<text x="{cx}" y="{cy - ry + 15:.1f}" text-anchor="middle" font-family="{MONO}" font-size="9.4" font-weight="700" letter-spacing=".06em" fill="{idc}">{esc(uc_id)}</text>')
    base = cy + 4 - (n - 1) * 8
    for i, ln in enumerate(lines):
        out.append(f'<text x="{cx}" y="{base + i*16.5:.1f}" text-anchor="middle" font-size="12.2" font-weight="600" fill="{txtc}">{esc(ln)}</text>')
        if tw(ln, 12.2, True) > rx * 1.72:
            WARNINGS.append(f'usecase line too wide ({uc_id}): {ln}')
    return ''.join(out)


def actor(x, y, lines, stereotype=None, color='#0b3d70'):
    """Stick figure with (x,y) = centre of head."""
    s = [f'<g class="uml-actor" stroke="{color}" stroke-width="1.5" fill="none">']
    s.append(f'<circle cx="{x}" cy="{y}" r="10"/>')
    s.append(f'<line x1="{x}" y1="{y+10}" x2="{x}" y2="{y+38}"/>')
    s.append(f'<line x1="{x-17}" y1="{y+20}" x2="{x+17}" y2="{y+20}"/>')
    s.append(f'<line x1="{x}" y1="{y+38}" x2="{x-13}" y2="{y+60}"/>')
    s.append(f'<line x1="{x}" y1="{y+38}" x2="{x+13}" y2="{y+60}"/>')
    s.append('</g>')
    for i, ln in enumerate(lines):
        s.append(f'<text x="{x}" y="{y+78+i*15:.1f}" text-anchor="middle" font-size="12.2" font-weight="700" fill="#12223a">{esc(ln)}</text>')
    if stereotype:
        s.append(f'<text x="{x}" y="{y+78+len(lines)*15+1:.1f}" text-anchor="middle" font-family="{MONO}" font-size="9.2" font-weight="700" fill="#3b82c4">{esc(stereotype)}</text>')
    return ''.join(s)


# ---------------------------------------------------------------- connectors
def conn(points, color=LINE, width=1.35, dash=None, start=None, end=None, uid='d', opacity=None):
    d = 'M' + ' L'.join(f'{p[0]:.1f},{p[1]:.1f}' for p in points)
    m1 = f' marker-start="url(#{uid}-{start})"' if start else ''
    m2 = f' marker-end="url(#{uid}-{end})"' if end else ''
    ds = f' stroke-dasharray="{dash}"' if dash else ''
    op = f' opacity="{opacity}"' if opacity else ''
    return f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{width}" stroke-linejoin="round" stroke-linecap="round"{ds}{m1}{m2}{op}/>'


def label(x, y, text, size=10.6, color=MUTED, anchor='middle', bold=False, mono=False, bg=False):
    fam = f' font-family="{MONO}"' if mono else ''
    fw = ' font-weight="700"' if bold else ''
    out = []
    if bg:
        w = tw(text, size, bold) + 7
        x0 = x - w / 2 if anchor == 'middle' else (x - 2 if anchor == 'start' else x - w + 2)
        out.append(f'<rect x="{x0:.1f}" y="{y-size+0.5:.1f}" width="{w:.1f}" height="{size+4:.1f}" rx="4" fill="#f8fbff" opacity=".92"/>')
    out.append(f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-size="{size}"{fw}{fam} fill="{color}">{esc(text)}</text>')
    return ''.join(out)


def note(x, y, w, lines, title=None, tint='#fffbeb', edge='#e7c07a', ink='#78350f'):
    lh = 15.2
    h = 14 + (len(lines) * lh) + (18 if title else 0)
    s = ['<g class="uml-note">',
         f'<path d="M{x},{y} H{x+w-13} L{x+w},{y+13} V{y+h} H{x} Z" fill="{tint}" stroke="{edge}" stroke-width="1.1"/>',
         f'<path d="M{x+w-13},{y} V{y+13} H{x+w}" fill="none" stroke="{edge}" stroke-width="1.1"/>']
    cy = y + 16
    if title:
        s.append(f'<text x="{x+9}" y="{cy:.1f}" font-size="8.8" font-weight="800" letter-spacing=".09em" fill="{ink}">{esc(title.upper())}</text>')
        cy += 17
    for ln in lines:
        s.append(f'<text x="{x+9}" y="{cy:.1f}" font-size="10.8" fill="{ink}">{esc(ln)}</text>')
        cy += lh
        if tw(ln, 10.8) > w - 22:
            WARNINGS.append(f'note line overflow: {ln}')
    s.append('</g>')
    return ''.join(s), h


def legend(x, y, w, items, title='LEYENDA'):
    """items: list of (kind, text). kind: 'elli','line','dash','solid','tri','dia','note'"""
    row = 21
    h = 26 + len(items) * row + 6
    s = [f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="9" fill="#ffffff" stroke="#dbe6f2" stroke-width="1.1"/>',
         f'<text x="{x+12}" y="{y+19}" font-size="8.8" font-weight="800" letter-spacing=".1em" fill="#0f4c8a">{esc(title)}</text>']
    cy = y + 38
    for kind, text in items:
        if kind == 'elli':
            s.append(f'<ellipse cx="{x+26}" cy="{cy-3.5}" rx="15" ry="7" fill="#ffffff" stroke="#0f4c8a" stroke-width="1.2"/>')
        elif kind == 'include':
            s.append(f'<ellipse cx="{x+26}" cy="{cy-3.5}" rx="15" ry="7" fill="#f8fbff" stroke="#7fa8c9" stroke-width="1.2" stroke-dasharray="4 3"/>')
        elif kind == 'extend':
            s.append(f'<ellipse cx="{x+26}" cy="{cy-3.5}" rx="15" ry="7" fill="#fffaf0" stroke="#d9a441" stroke-width="1.2" stroke-dasharray="4 3"/>')
        elif kind == 'line':
            s.append(f'<line x1="{x+9}" y1="{cy-3.5}" x2="{x+44}" y2="{cy-3.5}" stroke="#4b6d92" stroke-width="1.4"/>')
        elif kind == 'dash':
            s.append(f'<line x1="{x+9}" y1="{cy-3.5}" x2="{x+44}" y2="{cy-3.5}" stroke="#4b6d92" stroke-width="1.4" stroke-dasharray="5 3"/>')
            s.append(f'<path d="M{x+36},{cy-8} L{x+45},{cy-3.5} L{x+36},{cy+1}" fill="none" stroke="#4b6d92" stroke-width="1.4"/>')
        elif kind == 'tri':
            s.append(f'<line x1="{x+9}" y1="{cy-3.5}" x2="{x+34}" y2="{cy-3.5}" stroke="#0f4c8a" stroke-width="1.35" stroke-dasharray="5 3"/>')
            s.append(f'<path d="M{x+45},{cy-3.5} L{x+33},{cy-9} L{x+33},{cy+2} Z" fill="#fff" stroke="#0f4c8a" stroke-width="1.2"/>')
        elif kind == 'dia':
            s.append(f'<line x1="{x+9}" y1="{cy-3.5}" x2="{x+45}" y2="{cy-3.5}" stroke="#0f4c8a" stroke-width="1.35"/>')
            s.append(f'<path d="M{x+9},{cy-3.5} L{x+15},{cy-8} L{x+21},{cy-3.5} L{x+15},{cy+1} Z" fill="#0f4c8a" stroke="#0f4c8a" stroke-width="1"/>')
        elif kind == 'actor':
            s.append(f'<g stroke="#0b3d70" stroke-width="1.3" fill="none"><circle cx="{x+26}" cy="{cy-10}" r="3.6"/>'
                     f'<line x1="{x+26}" y1="{cy-6.4}" x2="{x+26}" y2="{cy+1}"/>'
                     f'<line x1="{x+19}" y1="{cy-3}" x2="{x+33}" y2="{cy-3}"/>'
                     f'<line x1="{x+26}" y1="{cy+1}" x2="{x+21}" y2="{cy+6}"/>'
                     f'<line x1="{x+26}" y1="{cy+1}" x2="{x+31}" y2="{cy+6}"/></g>')
        elif kind == 'flag':
            s.append(f'<rect x="{x+10}" y="{cy-9}" width="32" height="11" rx="2" fill="#fffbeb" stroke="#e7c07a" stroke-width="1"/>')
        s.append(f'<text x="{x+56}" y="{cy}" font-size="10.6" fill="#3d5068">{esc(text)}</text>')
        if tw(text, 10.6) > w - 70:
            WARNINGS.append(f'legend text overflow: {text}')
        cy += row
    return ''.join(s)


def ell_edge(cx, cy, rx, ry, px, py, pad=0.0):
    """Point on the ellipse boundary in the direction of (px,py)."""
    t = math.atan2((py - cy) / ry, (px - cx) / rx)
    return (cx + (rx + pad) * math.cos(t), cy + (ry + pad) * math.sin(t))


def chip(x, y, text, color='#0f4c8a', fill='#eef6fb', edge='#cfe2f0'):
    w = tw(text, 9.4, True) + 14
    s = (f'<rect x="{x}" y="{y}" width="{w:.1f}" height="17" rx="8.5" fill="{fill}" stroke="{edge}" stroke-width="1"/>'
         f'<text x="{x+w/2:.1f}" y="{y+12}" text-anchor="middle" font-size="9.4" font-weight="800" fill="{color}">{esc(text)}</text>')
    return s, w
