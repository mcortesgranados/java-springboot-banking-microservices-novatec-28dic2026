# -*- coding: utf-8 -*-
"""Comprueba enlaces locales, anclas y estructura de los HTML de doc/."""
import io
import os
import re

DOC = r"E:\java-springboot-banking-microservices-novatec-28dic2026\docs"
files = ['index.html', 'casos-de-uso.html', 'diagrama-de-clases.html', 'diagrama-de-secuencia.html', 'diagrama-de-estados.html', 'modelo-de-datos.html', 'arquitectura.html', 'despliegue.html', 'plan-implementacion.html', 'verificacion.html']
ids = {}
for f in files:
    s = io.open(os.path.join(DOC, f), encoding='utf-8').read()
    ids[f] = set(re.findall(r'id="([^"]+)"', s))
    print(f, len(s), 'chars', 'svg:', s.count('<svg'), 'sections:', len(re.findall(r'<section', s)))

problems = []
for f in files:
    s = io.open(os.path.join(DOC, f), encoding='utf-8').read()
    for href in re.findall(r'href="([^"]+)"', s):
        if href.startswith('#'):
            if href[1:] not in ids[f]:
                problems.append((f, href, 'ancla inexistente'))
        elif href.startswith('http'):
            pass
        else:
            target = href.split('#')[0]
            path = os.path.join(DOC, target)
            if not os.path.exists(path):
                problems.append((f, href, 'archivo inexistente'))
            elif '#' in href:
                frag = href.split('#')[1]
                if frag not in ids[target]:
                    problems.append((f, href, 'ancla inexistente en destino'))
print('PROBLEMAS:', problems if problems else 'ninguno')

# uc rows count in catalog
s = io.open(os.path.join(DOC, 'casos-de-uso.html'), encoding='utf-8').read()
print('filas UC en catalogo:', len(re.findall(r'<td><strong>UC-\d\d</strong></td>', s)))

# acentos rotos / entidades raras
for f in files:
    s = io.open(os.path.join(DOC, f), encoding='utf-8').read()
    bad = re.findall(r'Ã.|Â.', s)
    print(f, 'mojibake:', len(bad))
