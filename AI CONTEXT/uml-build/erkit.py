# -*- coding: utf-8 -*-
"""Primitivas para el modelo de datos: cajas de tabla con columnas y tipos, compartimento de
indices y restricciones, contenedor de base de datos y enlace logico (sin FK)."""
import svgkit as k

MONO = k.MONO
INK = '#0f3559'
TYPE = '#6b7f95'
NULLC = '#a3b1c2'
DEF = '#53647a'
HEAD_H = 36.0
ROW_H = 22.0
SEP_H = 16.0
PAD = 4.0
GUTTER = 36.0
NAME_FS = 11.2
TYPE_FS = 10.2
IDX_FS = 9.9
IDX_NAME_FS = 10.0
IDX_LH = 15.6
IDX_GAP = 3.0
CH = 0.60
LINK = '#b45309'

BADGE = {
    'PK':  ('#0b3d70', '#ffffff', '#0b3d70'),
    'UQ':  ('#dff3ee', '#0f6b5c', '#8ed3ba'),
    'UX':  ('#ffe8c2', '#8a4a06', '#e0b982'),
    'LOG': ('#ede9fe', '#5b21b6', '#c4b5fd'),
    'IX':  ('#e8f2fb', '#0f4c8a', '#bcd6ec'),
    'CK':  ('#eef2f7', '#475569', '#c3cfdc'),
}


def mw(s, size):
    """Ancho aproximado de un texto monoespaciado."""
    return len(s) * size * CH


def badge(x, y, kind):
    fill, fg, edge = BADGE[kind]
    return (f'<rect x="{x:.1f}" y="{y:.1f}" width="26" height="13.4" rx="3.5" fill="{fill}" stroke="{edge}" stroke-width="1"/>'
            f'<text x="{x + 13:.1f}" y="{y + 9.9:.1f}" text-anchor="middle" font-size="8.2" font-weight="800" fill="{fg}">{k.esc(kind)}</text>')


def table(x, y, w, name, service, cols, idx=(), uid='er'):
    """Caja de tabla. cols: ('--', 'ETIQUETA') para un separador de grupo o
    (marca, columna, tipo[, nullable]) con marca en PK/UQ/UX/LOG/IX/CK o None.
    idx: lista de (marca, nombre, definicion) con definicion str o lista de lineas."""
    flow = []
    body = PAD
    for c in cols:
        if c[0] == '--':
            flow.append(('sep', c[1]))
            body += SEP_H
        else:
            flow.append(('row', c))
            body += ROW_H
    body += PAD

    ents = []
    for it in idx:
        kind, nm, defs = it
        lines = [] if not defs else ([defs] if isinstance(defs, str) else list(defs))
        inline = False
        if len(lines) == 1 and 44 + mw(nm, IDX_NAME_FS) + mw(' ' + lines[0], IDX_FS) <= w - 12:
            inline = True
        n = 1 if (not lines or inline) else 1 + len(lines)
        ents.append((kind, nm, lines, inline, n))
    idx_h = 0.0
    if ents:
        idx_h = 32.0 + sum(e[4] * IDX_LH + IDX_GAP for e in ents) - IDX_GAP + 8.0
    h = HEAD_H + body + idx_h

    out = ['<g class="uml-table">']
    out.append(f'<rect x="{x + 2}" y="{y + 3}" width="{w}" height="{h:.1f}" rx="9" fill="#0b2a4a" opacity=".07"/>')
    out.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h:.1f}" rx="9" fill="#ffffff" stroke="#a9bdd4" stroke-width="1.15"/>')
    out.append(f'<path d="M{x + 9},{y} H{x + w - 9} A9,9 0 0 1 {x + w},{y + 9} V{y + HEAD_H:.1f} H{x} V{y + 9} A9,9 0 0 1 {x + 9},{y} Z" fill="url(#{uid}-gent)"/>')
    out.append(f'<text x="{x + 13}" y="{y + 24.5:.1f}" font-family="{MONO}" font-size="14.0" font-weight="700" fill="#ffffff">{k.esc(name)}</text>')
    if service:
        out.append(f'<text x="{x + w - 13}" y="{y + 23.5:.1f}" text-anchor="end" font-size="8.4" font-weight="700" letter-spacing=".1em" fill="#a5f3fc">{k.esc(service)}</text>')
        if mw(name, 14.6) + k.tw(service.upper(), 8.4, True) * 1.12 + 36 > w:
            k.WARNINGS.append(f'er header overflow: {name} / {service}')

    cy = y + HEAD_H + PAD
    nx = x + 10 + GUTTER
    tx = x + w - 12
    for i, (kind, item) in enumerate(flow):
        if kind == 'sep':
            my = cy + SEP_H / 2.0
            lab = item
            out.append(f'<text x="{x + 12}" y="{my + 3.1:.1f}" font-size="8.2" font-weight="800" letter-spacing=".09em" fill="#7c8fa5">{k.esc(lab)}</text>')
            lx = x + 12 + k.tw(lab, 8.2, True) * 1.14 + 10
            out.append(f'<line x1="{lx:.1f}" y1="{my:.1f}" x2="{x + w - 12}" y2="{my:.1f}" stroke="#e3ebf4" stroke-width="1"/>')
            cy += SEP_H
            continue
        b, cn, ct = item[0], item[1], item[2]
        nullable = len(item) > 3 and item[3]
        base = cy + 15.4
        if b:
            out.append(badge(x + 10, cy + (ROW_H - 13.4) / 2.0, b))
        out.append(f'<text x="{nx}" y="{base:.1f}" font-family="{MONO}" font-size="{NAME_FS}" fill="{INK}">{k.esc(cn)}</text>')
        if nullable:
            out.append(f'<text x="{tx}" y="{base - 0.2:.1f}" text-anchor="end" font-family="{MONO}" font-size="{TYPE_FS}"><tspan fill="{TYPE}">{k.esc(ct)}</tspan><tspan fill="{NULLC}"> NULL</tspan></text>')
            tw_ = mw(ct, TYPE_FS) + mw(' NULL', TYPE_FS)
        else:
            out.append(f'<text x="{tx}" y="{base - 0.2:.1f}" text-anchor="end" font-family="{MONO}" font-size="{TYPE_FS}" fill="{TYPE}">{k.esc(ct)}</text>')
            tw_ = mw(ct, TYPE_FS)
        if nx + mw(cn, NAME_FS) + 12 > tx - tw_:
            k.WARNINGS.append(f'er column overflow: {name}.{cn} ({ct})')
        if i < len(flow) - 1:
            out.append(f'<line x1="{x + 1}" y1="{cy + ROW_H:.1f}" x2="{x + w - 1}" y2="{cy + ROW_H:.1f}" stroke="#edf3f9" stroke-width="1"/>')
        cy += ROW_H

    if ents:
        yi = y + HEAD_H + body
        out.append(f'<path d="M{x},{yi:.1f} H{x + w} V{y + h - 9:.1f} A9,9 0 0 1 {x + w - 9},{y + h:.1f} H{x + 9} A9,9 0 0 1 {x},{y + h - 9:.1f} Z" fill="#f6f9fd"/>')
        out.append(f'<line x1="{x}" y1="{yi:.1f}" x2="{x + w}" y2="{yi:.1f}" stroke="#a9bdd4" stroke-width="1.15"/>')
        out.append(f'<text x="{x + 13}" y="{yi + 14.8:.1f}" font-size="8.2" font-weight="800" letter-spacing=".1em" fill="#0f4c8a">ÍNDICES Y RESTRICCIONES</text>')
        ye = yi + 32.0
        bnx = x + 44
        for kind, nm, lines, inline, n in ents:
            out.append(badge(x + 12, ye - 10.3, kind))
            if not lines:
                out.append(f'<text x="{bnx}" y="{ye:.1f}" font-family="{MONO}" font-size="{IDX_NAME_FS}" font-weight="700" fill="{INK}">{k.esc(nm)}</text>')
                if bnx + mw(nm, IDX_NAME_FS) > x + w - 10:
                    k.WARNINGS.append(f'er idx overflow: {name} :: {nm}')
            elif inline:
                out.append(f'<text x="{bnx}" y="{ye:.1f}" font-family="{MONO}" font-size="{IDX_NAME_FS}" fill="{INK}"><tspan font-weight="700">{k.esc(nm)}</tspan><tspan fill="{DEF}" font-size="{IDX_FS}"> {k.esc(lines[0])}</tspan></text>')
                if bnx + mw(nm, IDX_NAME_FS) + mw(' ' + lines[0], IDX_FS) > x + w - 10:
                    k.WARNINGS.append(f'er idx overflow: {name} :: {nm} {lines[0]}')
            else:
                out.append(f'<text x="{bnx}" y="{ye:.1f}" font-family="{MONO}" font-size="{IDX_NAME_FS}" font-weight="700" fill="{INK}">{k.esc(nm)}</text>')
                for j, ln in enumerate(lines):
                    yy = ye + (j + 1) * IDX_LH
                    out.append(f'<text x="{bnx}" y="{yy:.1f}" font-family="{MONO}" font-size="{IDX_FS}" fill="{DEF}">{k.esc(ln)}</text>')
                    if bnx + mw(ln, IDX_FS) > x + w - 10:
                        k.WARNINGS.append(f'er idx def overflow: {name} :: {ln}')
            ye += n * IDX_LH + IDX_GAP
    out.append('</g>')
    return ''.join(out), h


def row_center(y, cols, name):
    """Centro vertical de la fila de la columna `name` dentro de una tabla en y."""
    cy = y + HEAD_H + PAD
    for c in cols:
        if c[0] == '--':
            cy += SEP_H
        else:
            if c[1] == name:
                return cy + ROW_H / 2.0
            cy += ROW_H
    raise KeyError(name)


def db_box(x, y, w, h, title, sub='PostgreSQL'):
    out = ['<g class="uml-db">']
    out.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h:.1f}" rx="13" fill="#fbfdff" stroke="#b9cde2" stroke-width="1.3"/>')
    ix, iy = x + 16, y + 13
    out.append(f'<path d="M{ix},{iy + 4} v11.5 a7,3.2 0 0 0 14,0 v-11.5" fill="#e8f2fb" stroke="#0f4c8a" stroke-width="1.2"/>')
    out.append(f'<ellipse cx="{ix + 7}" cy="{iy + 4}" rx="7" ry="3.2" fill="#dbe9f7" stroke="#0f4c8a" stroke-width="1.2"/>')
    out.append(f'<text x="{x + 40}" y="{y + 25.5:.1f}" font-size="11.6" font-weight="800" fill="#0f3559">{k.esc(title)}</text>')
    out.append(f'<text x="{x + w - 14}" y="{y + 25:.1f}" text-anchor="end" font-family="{MONO}" font-size="8.8" font-weight="700" letter-spacing=".06em" fill="#6b7f95">{k.esc(sub.upper())}</text>')
    out.append(f'<line x1="{x + 1}" y1="{y + 38}" x2="{x + w - 1}" y2="{y + 38}" stroke="#dbe6f2" stroke-width="1.1"/>')
    if k.tw(title, 11.6, True) + k.tw(sub.upper(), 8.8, True) * 1.08 + 92 > w:
        k.WARNINGS.append(f'er db title overflow: {title}')
    out.append('</g>')
    return ''.join(out)


def logical_link(x1, y1, x2, y2, color=LINK, width=1.6, tick=13.0, foot=15.0, spread=7.0):
    """Enlace logico discontinuo: marca de uno en (x1,y1) y pata de gallo en (x2,y2)."""
    dx, dy = x2 - x1, y2 - y1
    L = (dx * dx + dy * dy) ** 0.5
    ux, uy = dx / L, dy / L
    ax, ay = x1 + ux * tick, y1 + uy * tick
    bx, by = x2 - ux * foot, y2 - uy * foot
    px, py = -uy, ux
    out = [k.conn([(ax, ay), (bx, by)], color=color, width=width, dash='6 4')]
    out.append(f'<line x1="{ax + px * (spread + 1):.1f}" y1="{ay + py * (spread + 1):.1f}" x2="{ax - px * (spread + 1):.1f}" y2="{ay - py * (spread + 1):.1f}" stroke="{color}" stroke-width="{width}" stroke-linecap="round"/>')
    for kk in (-1, 0, 1):
        out.append(f'<line x1="{bx:.1f}" y1="{by:.1f}" x2="{x2:.1f}" y2="{y2 + kk * spread:.1f}" stroke="{color}" stroke-width="{width}" stroke-linecap="round"/>')
    return ''.join(out)


def legend(x, y, w, items, title='LEYENDA'):
    """items: (tipo, texto) con tipo en 'link', 'crow', 'log', 'pk'."""
    row = 21
    h = 26 + len(items) * row + 6
    s = [f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="9" fill="#ffffff" stroke="#dbe6f2" stroke-width="1.1"/>',
         f'<text x="{x + 12}" y="{y + 19}" font-size="8.8" font-weight="800" letter-spacing=".1em" fill="#0f4c8a">{k.esc(title)}</text>']
    cy = y + 38
    for kind, text in items:
        if kind == 'link':
            s.append(f'<line x1="{x + 9}" y1="{cy - 3.5}" x2="{x + 44}" y2="{cy - 3.5}" stroke="{LINK}" stroke-width="1.6" stroke-dasharray="6 4"/>')
            s.append(f'<line x1="{x + 15}" y1="{cy - 9.5}" x2="{x + 15}" y2="{cy + 2.5}" stroke="{LINK}" stroke-width="1.6"/>')
        elif kind == 'crow':
            s.append(f'<line x1="{x + 9}" y1="{cy - 3.5}" x2="{x + 36}" y2="{cy - 3.5}" stroke="{LINK}" stroke-width="1.6"/>')
            s.append(f'<path d="M{x + 36},{cy - 3.5} L{x + 44},{cy - 9.5} M{x + 36},{cy - 3.5} L{x + 44},{cy - 3.5} M{x + 36},{cy - 3.5} L{x + 44},{cy + 2.5}" fill="none" stroke="{LINK}" stroke-width="1.6"/>')
        elif kind in ('pk', 'log'):
            s.append(badge(x + 12, cy - 10.2, kind.upper()))
        s.append(f'<text x="{x + 56}" y="{cy}" font-size="10.6" fill="#3d5068">{k.esc(text)}</text>')
        if k.tw(text, 10.6) > w - 70:
            k.WARNINGS.append(f'er legend text overflow: {text}')
        cy += row
    return ''.join(s)


def note_h(nlines, title=True):
    return 14 + nlines * 15.2 + (18 if title else 0)
