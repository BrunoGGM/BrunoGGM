"""Genera una barra de ventana o un botón SVG para Bruno.OS."""
import argparse, re
from pathlib import Path
from html import escape

icons = {
 'web':'<circle r="14"/><ellipse rx="6" ry="14"/><path d="M-14 0H14M-11 -8H11M-11 8H11"/>',
 'linkedin':'<rect x="-15" y="-15" width="30" height="30" rx="4" fill="#142032"/><text x="-11" y="9" fill="white" font-family="sans-serif" font-size="25" stroke="none">in</text>',
 'folder':'<path d="M-15 11V-12H-3L1 -7H15V11ZM-15 -3H15"/>',
 'pulse':'<path d="M-17 0H-8L-4 -12L3 12L8 0H17"/>',
 'terminal':'<path d="M-12 -9L-3 0L-12 9M0 9H14"/>'
}
p=argparse.ArgumentParser(description=__doc__)
p.add_argument('tipo',choices=['window','button'])
p.add_argument('nombre')
p.add_argument('titulo')
p.add_argument('--color',default='#62d7c1')
p.add_argument('--icon',choices=icons,default='terminal')
p.add_argument('--force',action='store_true')
a=p.parse_args()
if not re.fullmatch('[a-z0-9_-]+',a.nombre) or not re.fullmatch('#[0-9a-fA-F]{6}',a.color):
    p.error('Usa un nombre sencillo y un color #RRGGBB')
btn=a.tipo=='button'
width=max(232,91+15*len(a.titulo)) if btn else max(600,125+16*len(a.titulo))
title=escape(a.titulo)
art=f'<g transform="translate(34 30)" fill="none" stroke="#142032" stroke-width="3">{icons[a.icon]}</g>' if btn else f'<text x="{width-74}" y="39">_ ×</text>'
folder='buttons' if btn else 'windows'
path=Path(f'assets/{folder}/{a.nombre}.svg')
path.parent.mkdir(parents=True,exist_ok=True)
svg=f"""<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="68" viewBox="0 0 {width} 68">
<title>{title}</title>
<g font-family="monospace" font-weight="bold" font-size="23" fill="#142032">
<rect width="{width}" height="68" rx="7" fill="#243448"/>
<rect x="2" y="2" width="{width-4}" height="58" rx="5" fill="{a.color}" stroke="#eefaff"/>
{art}<text x="{63 if btn else 20}" y="39">{title}</text></g></svg>"""
with path.open('w' if a.force else 'x',encoding='utf8') as f:
    f.write(svg)
print(f'<img src="{path.as_posix()}" width="{160 if btn else "100%"}" alt="{title}">')
