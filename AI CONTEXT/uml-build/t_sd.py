# -*- coding: utf-8 -*-
"""Renderiza uno o varios diagramas de secuencia a HTML aislado para revisarlos con Chrome."""
import sys
import importlib
import os
import svgkit as k

TMP = r'C:\Users\user\AppData\Local\Temp\umlbuild'
os.makedirs(TMP, exist_ok=True)

for name in sys.argv[1:]:
    k.WARNINGS.clear()
    mod = importlib.import_module(name)
    svg = mod.build()
    print(name, 'WARNINGS:', k.WARNINGS if k.WARNINGS else 'ninguno')
    html = ('<!DOCTYPE html><html><head><meta charset="utf-8">'
            '<style>html,body{margin:0;background:#fff}svg{width:' + str(mod.W) + 'px;height:' + str(mod.H) + 'px;display:block}</style>'
            '</head><body>' + svg + '</body></html>')
    path = os.path.join(TMP, name + '.html')
    open(path, 'w', encoding='utf-8').write(html)
    print('written', path, len(svg))
