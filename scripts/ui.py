"""Genera una barra de ventana o un botón SVG para Bruno.OS."""
import argparse, re, sys
from pathlib import Path
from html import escape

sys.path.insert(0, str(Path(__file__).resolve().parent))
from dock import SIZES, VARIANTS, render_button
from theme import readable_text, resolve_theme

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
p.add_argument('--color',help='Color explícito; por defecto usa el tema activo')
p.add_argument('--icon',default='terminal',help='Icono incluido o SVG en assets/dock/icons/')
p.add_argument('--force',action='store_true')
p.add_argument('--style',choices=['dock','classic',*VARIANTS],default='dock',help='Estilo del botón')
p.add_argument('--width',type=int,help='Ancho del SVG de ventana')
p.add_argument('--size',choices=SIZES,help='Tamaño en floating o taskbar')
p.add_argument('--show-label',action=argparse.BooleanOptionalAction,help='Mostrar la etiqueta en floating o taskbar')
p.add_argument('--active',action='store_true',help='Mostrar el indicador de activo en floating o taskbar')
a=p.parse_args()
palette=resolve_theme()
if a.style in VARIANTS:
    if a.tipo != 'button' or not re.fullmatch(r'[a-z][a-z0-9_-]{0,47}', a.nombre):
        p.error('Usa button y un nombre sencillo para floating o taskbar')
    if not a.titulo.strip() or len(a.titulo) > 50 or any(ord(char) < 32 for char in a.titulo):
        p.error('Usa una etiqueta de una línea de hasta 50 caracteres')
    if a.color and a.color not in {*palette["colors"], "neutral"} and not re.fullmatch(r'#[0-9a-fA-F]{6}', a.color):
        p.error('El color debe ser neutral, un rol del tema o #RRGGBB')
    button = {"icon": a.icon, "label": a.titulo}
    if a.color:
        button["color"] = a.color
    if a.active:
        button["active"] = True
    if a.show_label is not None:
        button["show_label"] = a.show_label
    try:
        svg = render_button(button, a.style, palette, size=a.size or "medium")
        path = Path("assets/buttons") / f"{a.nombre}.svg"
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("w" if a.force else "x", encoding="utf-8") as output:
            output.write(svg)
    except (ValueError, OSError) as exc:
        p.error(str(exc))
    print(f'<img src="{path.as_posix()}" alt="{escape(a.titulo)}">')
    sys.exit(0)
if a.size is not None or a.active:
    p.error('--size y --active solo se aplican a floating o taskbar')
if a.icon not in icons:
    p.error('Para dock y classic usa web, linkedin, folder, pulse o terminal')
color=a.color or palette['mint']
if not re.fullmatch('[a-z0-9_-]+',a.nombre) or not re.fullmatch('#[0-9a-fA-F]{6}',color):
    p.error('Usa un nombre sencillo y un color #RRGGBB')
btn=a.tipo=='button'
width=260 if btn else (a.width or max(600,125+16*len(a.titulo)))
title=escape(a.titulo)
icon_text=readable_text(color)
art=f'<g transform="translate(34 30)" fill="none" stroke="{icon_text}" stroke-width="3">{icons[a.icon]}</g>' if btn else f'<text x="{width-74}" y="39">_ ×</text>'
folder='buttons' if btn else 'windows'
path=Path(f'assets/{folder}/{a.nombre}.svg')
path.parent.mkdir(parents=True,exist_ok=True)
svg=f"""<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="68" viewBox="0 0 {width} 68">
<title>{title}</title>
<g font-family="monospace" font-weight="bold" font-size="23" fill="{readable_text(color)}">
<rect width="{width}" height="68" rx="7" fill="{palette['desk']}"/>
<rect x="2" y="2" width="{width-4}" height="58" rx="5" fill="{color}" stroke="{palette['ink']}"/>
{art}<text x="{63 if btn else 20}" y="39">{title}</text></g></svg>"""
if btn:
    if len(a.titulo)>20:
        p.error("Usa hasta 20 caracteres para el botón")
    size=min(23,270//max(1,len(a.titulo)))
    svg=svg.replace('height="68" viewBox="0 0 260 68"', 'height="78" viewBox="0 -5 260 78"').replace('font-size="23"',f'font-size="{size}"')
    if a.style=='dock':
        svg=f"""<svg xmlns="http://www.w3.org/2000/svg" width="260" height="78" viewBox="0 0 260 78">
<title>{title}</title>
<rect x="2" y="2" width="256" height="74" rx="14" fill="{palette['panel']}" stroke="{color}" stroke-width="3"/>
<rect x="12" y="11" width="56" height="56" rx="10" fill="{color}"/>
<g font-family="monospace" font-weight="bold">
<g transform="translate(6 9)" fill="{icon_text}">{art}</g>
<text x="80" y="40" font-size="{size}" fill="{palette['ink']}">{title}</text>
</g>
<path d="M81 55h32" stroke="{color}" stroke-width="5" stroke-linecap="round"/>
<path d="M231 26h10v10m0-10-13 13" fill="none" stroke="{color}" stroke-width="3"/>
</svg>"""
with path.open('w' if a.force else 'x',encoding='utf8') as f:
    f.write(svg)
print(f'<img src="{path.as_posix()}" width="{160 if btn else "100%"}" alt="{title}">')
