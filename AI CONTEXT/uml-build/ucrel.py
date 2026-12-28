# -*- coding: utf-8 -*-
"""Relación «include» / «extend» entre elipses de caso de uso."""
import svgkit as k


def rel(a, b, uid, kind='include', text=None, t=0.5, dx=0.0, dy=-9.0, anchor='middle'):
    x1, y1 = k.ell_edge(*a, b[0], b[1], pad=3)
    x2, y2 = k.ell_edge(*b, x1, y1, pad=9)
    color = '#2f74ad' if kind == 'include' else '#b45309'
    s = k.conn([(x1, y1), (x2, y2)], color=color, width=1.3, dash='6 4',
               end=('openblue' if kind == 'include' else 'openamber'), uid=uid)
    if text:
        mx = x1 + (x2 - x1) * t + dx
        my = y1 + (y2 - y1) * t + dy
        s += k.label(mx, my, text, size=9.2, color=color, anchor=anchor, bold=True, bg=True)
    return s
