# -*- coding: utf-8 -*-
"""Primitivas para diagramas de secuencia UML: participantes, lineas de vida, mensajes y marcos."""
import svgkit as k

INK = '#20395a'


def defs(uid):
    return f'''<defs>
<linearGradient id="{uid}-gent" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#0a3565"/><stop offset="1" stop-color="#11608f"/></linearGradient>
<linearGradient id="{uid}-gsvc" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#0f4c8a"/><stop offset="1" stop-color="#1565a8"/></linearGradient>
<marker id="{uid}-a" viewBox="0 0 10 10" refX="8.8" refY="5" markerWidth="6.4" markerHeight="6.4" orient="auto"><path d="M0,0.7 L9.4,5 L0,9.3 Z" fill="#1f3a56"/></marker>
<marker id="{uid}-b" viewBox="0 0 10 10" refX="8.8" refY="5" markerWidth="6.4" markerHeight="6.4" orient="auto"><path d="M0,0.7 L9.4,5 L0,9.3 Z" fill="#0f4c8a"/></marker>
<marker id="{uid}-r" viewBox="0 0 10 10" refX="8.8" refY="5" markerWidth="6.4" markerHeight="6.4" orient="auto"><path d="M0,0.7 L9.4,5 L0,9.3 Z" fill="#b45309"/></marker>
<marker id="{uid}-g" viewBox="0 0 10 10" refX="8.8" refY="5" markerWidth="6.4" markerHeight="6.4" orient="auto"><path d="M0,0.7 L9.4,5 L0,9.3 Z" fill="#047857"/></marker>
<marker id="{uid}-o" viewBox="0 0 10 10" refX="8.4" refY="5" markerWidth="7.2" markerHeight="7.2" orient="auto"><path d="M1.2,1.1 L9,5 L1.2,8.9" fill="none" stroke="#4b6d92" stroke-width="1.5" stroke-linejoin="round" stroke-linecap="round"/></marker>
</defs>'''


def participant(cx, y, w, name, stereo=None, kind='adapter', uid='sd', h=46.0):
    """Cabecera de participante (caja de color) centrada en cx."""
    kk = k.KINDS[kind]
    fill = f'url(#{uid}-gent)' if kind == 'entity' else (f'url(#{uid}-gsvc)' if kind == 'service' else kk['fill'])
    lines = [name] if isinstance(name, str) else list(name)
    n = len(lines)
    content = (10.5 if stereo else 0.0) + n * 13.8
    top = y + (h - content) / 2.0
    out = ['<g class="uml-lifeline">']
    out.append(f'<rect x="{cx - w / 2 + 1.5:.1f}" y="{y + 2.5:.1f}" width="{w}" height="{h:.1f}" rx="7" fill="#0b2a4a" opacity=".08"/>')
    out.append(f'<rect x="{cx - w / 2:.1f}" y="{y}" width="{w}" height="{h:.1f}" rx="7" fill="{fill}" stroke="{kk["border"]}" stroke-width="1.1"/>')
    cur = top
    if stereo:
        out.append(f'<text x="{cx}" y="{cur + 7.8:.1f}" text-anchor="middle" font-size="7.9" font-weight="700" letter-spacing=".08em" fill="{kk["stereo"]}">{k.esc(stereo).upper()}</text>')
        if k.tw(stereo.upper(), 7.9, True) * 1.09 > w - 12:
            k.WARNINGS.append(f'sd stereo overflow: {name} :: {stereo}')
        cur += 10.5
    for i, ln in enumerate(lines):
        out.append(f'<text x="{cx}" y="{cur + 10.8 + i * 13.8:.1f}" text-anchor="middle" font-size="11.0" font-weight="700" fill="{kk["name"]}">{k.esc(ln)}</text>')
        if k.tw(ln, 11.0, True) > w - 12:
            k.WARNINGS.append(f'sd headline overflow: {name} :: {ln}')
    out.append('</g>')
    return ''.join(out)


def lifeline(cx, y1, y2, color='#9db4cc'):
    return f'<line x1="{cx}" y1="{y1:.1f}" x2="{cx}" y2="{y2:.1f}" stroke="{color}" stroke-width="1.15" stroke-dasharray="5 5"/>'


def act(cx, y, h, fill='#e4effa', edge='#7fa8c9'):
    return f'<rect x="{cx - 4.6:.1f}" y="{y:.1f}" width="9.2" height="{h:.1f}" rx="1.6" fill="{fill}" stroke="{edge}" stroke-width="1"/>'


def msg(x1, x2, y, text, num=None, kind='sync', uid='sd', size=10.3, dx=0.0):
    """Mensaje horizontal. kind: sync (llamada), ret (respuesta), err, ok."""
    if kind == 'ret':
        color, dash, end = '#4b6d92', '5 4', 'o'
    elif kind == 'err':
        color, dash, end = '#b45309', '', 'r'
    elif kind == 'ok':
        color, dash, end = '#047857', '', 'g'
    else:
        color, dash, end = '#1f3a56', '', 'a'
    sgn = 1 if x2 > x1 else -1
    out = [k.conn([(x1, y), (x2 - sgn * 1.6, y)], color=color, width=1.45, dash=dash, end=end, uid=uid)]
    pre = f'{num} · ' if num else ''
    lw = (k.tw(pre, size, True) if num else 0.0) + k.tw(text, size)
    cx = (x1 + x2) / 2.0 + dx
    if lw + 8 > abs(x2 - x1) + 14:
        out.append(f'<rect x="{cx - lw / 2 - 4:.1f}" y="{y - size - 5.5:.1f}" width="{lw + 8:.1f}" height="{size + 5:.1f}" rx="3" fill="#fbfdff" opacity=".95"/>')
    parts = f'<tspan font-weight="800" fill="#0f4c8a">{k.esc(pre)}</tspan>' if num else ''
    out.append(f'<text x="{cx:.1f}" y="{y - 6.4:.1f}" text-anchor="middle" font-size="{size}" fill="{INK}">{parts}{k.esc(text)}</text>')
    if lw > 330:
        k.WARNINGS.append(f'sd label long ({lw:.0f}px): {text}')
    return ''.join(out)


def selfmsg(cx, y, text, num=None, w=34, h=26, kind='sync', uid='sd', size=10.3, limit=1200, side='right'):
    """Mensaje reflexivo (autollamada). side='left' dibuja el bucle a la izquierda."""
    if kind == 'ret':
        color, dash, end = '#4b6d92', '5 4', 'o'
    else:
        color, dash, end = '#1f3a56', '', 'a'
    pre = f'{num} · ' if num else ''
    lw = (k.tw(pre, size, True) if num else 0.0) + k.tw(text, size)
    by = y + h / 2.0 + 3.4
    if side == 'left':
        out = [k.conn([(cx, y), (cx - w, y), (cx - w, y + h), (cx + 1.6, y + h)], color=color, width=1.45, dash=dash, end=end, uid=uid)]
        tx = cx - w - 8
        out.append(f'<rect x="{tx - lw - 4:.1f}" y="{by - size - 2.5:.1f}" width="{lw + 8:.1f}" height="{size + 6:.1f}" rx="3" fill="#fbfdff" opacity=".95"/>')
        anchor = 'end'
        if tx - lw < 16:
            k.WARNINGS.append(f'sd self label overflow left ({tx - lw:.0f}px): {text}')
    else:
        out = [k.conn([(cx, y), (cx + w, y), (cx + w, y + h), (cx - 1.6, y + h)], color=color, width=1.45, dash=dash, end=end, uid=uid)]
        tx = cx + w + 8
        out.append(f'<rect x="{tx - 4:.1f}" y="{by - size - 2.5:.1f}" width="{lw + 8:.1f}" height="{size + 6:.1f}" rx="3" fill="#fbfdff" opacity=".95"/>')
        anchor = 'start'
        if tx + lw > limit:
            k.WARNINGS.append(f'sd self label overflow ({tx + lw:.0f}px): {text}')
    parts = f'<tspan font-weight="800" fill="#0f4c8a">{k.esc(pre)}</tspan>' if num else ''
    out.append(f'<text x="{tx:.1f}" y="{by:.1f}" text-anchor="{anchor}" font-size="{size}" fill="{INK}">{parts}{k.esc(text)}</text>')
    return ''.join(out)


def frame(x, y, w, h, tag, cond=''):
    """Marco de fragmento combinado (alt / opt / loop) con su etiqueta y guarda."""
    pw = k.tw(tag.upper(), 8.6, True) + 20
    th = 17.0
    out = [f'<rect x="{x}" y="{y}" width="{w}" height="{h:.1f}" fill="none" stroke="#8fb0cf" stroke-width="1.15"/>']
    out.append(f'<path d="M{x},{y} H{x + pw:.1f} V{y + th - 6:.1f} L{x + pw - 6:.1f},{y + th:.1f} H{x} Z" fill="#e9f2fa" stroke="#8fb0cf" stroke-width="1.1"/>')
    out.append(f'<text x="{x + 7}" y="{y + 12.2:.1f}" font-size="8.6" font-weight="800" letter-spacing=".08em" fill="#0f4c8a">{k.esc(tag.upper())}</text>')
    if cond:
        out.append(f'<text x="{x + pw + 8:.1f}" y="{y + 12.4:.1f}" font-size="9.4" fill="#3d5068">{k.esc(cond)}</text>')
        if k.tw(cond, 9.4) > w - pw - 24:
            k.WARNINGS.append(f'sd frame cond overflow: {cond}')
    return ''.join(out)


def else_bar(x, y, w, cond):
    return (f'<line x1="{x}" y1="{y}" x2="{x + w}" y2="{y}" stroke="#8fb0cf" stroke-width="1.1" stroke-dasharray="6 4"/>'
            f'<text x="{x + 9}" y="{y + 13.6:.1f}" font-size="9.4" fill="#3d5068">{k.esc(cond)}</text>')


def band(x, y, w, text, color='#0f4c8a'):
    return (f'<rect x="{x}" y="{y}" width="{w}" height="22" rx="5" fill="#eef5fb" stroke="#cfe0ef" stroke-width="1"/>'
            f'<text x="{x + 10}" y="{y + 15:.1f}" font-size="9.0" font-weight="800" letter-spacing=".06em" fill="{color}">{k.esc(text).upper()}</text>')


def mark(cx, y, text, color='#047857', size=9.0, limit=1200):
    """Hito sobre una linea de vida (commit, ack)."""
    w = k.tw(text, size, True)
    out = [f'<circle cx="{cx}" cy="{y}" r="3.8" fill="{color}"/>']
    out.append(f'<rect x="{cx + 7:.1f}" y="{y - size + 0.6:.1f}" width="{w + 8:.1f}" height="{size + 4:.1f}" rx="3" fill="#fbfdff" opacity=".95"/>')
    out.append(f'<text x="{cx + 11:.1f}" y="{y + 3.2:.1f}" font-size="{size}" font-weight="700" fill="{color}">{k.esc(text)}</text>')
    if cx + 11 + w > limit:
        k.WARNINGS.append(f'sd mark overflow: {text}')
    return ''.join(out)
