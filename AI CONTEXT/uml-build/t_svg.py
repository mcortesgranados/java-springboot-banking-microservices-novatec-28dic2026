# -*- coding: utf-8 -*-
import sys, importlib
import svgkit as k

mod = importlib.import_module(sys.argv[1])
svg = mod.build()
print('WARNINGS:')
for w in k.WARNINGS:
    print('  -', w)
html = '<!DOCTYPE html><html><head><meta charset="utf-8"><style>body{margin:0;background:#fff}svg{width:100%;height:auto;display:block}</style></head><body>' + svg + '</body></html>'
open(r'C:\Users\user\AppData\Local\Temp\umlbuild\t_svg.html', 'w', encoding='utf-8').write(html)
print('written', len(svg))
