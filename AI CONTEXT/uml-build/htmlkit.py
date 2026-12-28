# -*- coding: utf-8 -*-
"""Pequeños ayudantes de marcado."""


def rid(text, cls='rid'):
    return f'<span class="{cls}">{text}</span>'


def table(headers, rows, cls=''):
    th = ''.join(f'<th>{h}</th>' for h in headers)
    body = '\n'.join('<tr>' + ''.join(f'<td>{c}</td>' for c in r) + '</tr>' for r in rows)
    return (f'<div class="table-wrap"><table class="{cls}">\n<thead><tr>{th}</tr></thead>\n<tbody>\n{body}\n</tbody></table></div>')


def uml(svg, caption, tag=''):
    return (f'<figure class="uml">{svg}'
            f'<figcaption class="uml__cap"><span>{caption}</span><span>{tag}</span></figcaption></figure>')
