"""Anima un PNG transparente con el efecto de Bruno.OS."""
import argparse, math, re, sys
from pathlib import Path
from PIL import Image, ImageDraw
sys.path.insert(0, str(Path(__file__).resolve().parent))
from theme import resolve_theme
p=argparse.ArgumentParser(description=__doc__)
p.add_argument("png")
p.add_argument("nombre")
p.add_argument("--position",type=int,default=0)
p.add_argument("--force",action="store_true")
args=p.parse_args()
root=Path(".")
n=args.nombre
if not re.fullmatch("[a-z0-9_-]+",n): p.error("Nombre inválido")
png_path=Path(args.png)
if png_path.suffix.lower()=='.svg':
 try:
  import subprocess, tempfile
  with tempfile.TemporaryDirectory() as directory:
   rendered=Path(directory)/"icon.png"
   subprocess.run(
    ["ffmpeg","-hide_banner","-loglevel","error","-y","-i",str(png_path),str(rendered)],
    check=True,
   )
   a=Image.open(rendered).convert("RGBA")
 except (ImportError,OSError,subprocess.SubprocessError):
  p.error("Para animar SVG necesitas ffmpeg")
else:
 a=Image.open(png_path).convert("RGBA")
if not a.getbbox(): p.error("Imagen vacía")
a=a.crop(a.getbbox())
a.thumbnail((61,61),Image.Resampling.LANCZOS)
for i in [args.position]:
 if max(a.size)<58:a=a.resize(tuple(round(v*61/max(a.size)) for v in a.size),Image.Resampling.LANCZOS)
 out=root/'assets/gif/icons'/n;out.mkdir(parents=True,exist_ok=True)
 if (out/(n+".gif")).exists() and not args.force: p.error("Ya existe. Usa --force para reemplazarlo")
 fs=[]
 for k in range(48):
  phase=((k-2*(i%6)-3*(i//6))%48)/23
  u=math.sin(math.pi*phase)**2 if phase<1 else 0
  y=10-round(7*u)
  palette=resolve_theme()
  panel=palette['panel']; border=palette['border']; mint=palette['mint']
  def rgb(hex_color):
   value=hex_color.lstrip('#');return tuple(int(value[i:i+2],16) for i in (0,2,4))
  b=Image.new('RGB',(96,96),rgb(palette['desk']));d=ImageDraw.Draw(b)
  base=rgb(palette['panel'])
  highlight=tuple(round(c+(v-c)*u) for c,v in zip(base,rgb(mint)))
  d.rounded_rectangle((5,y+4,90,y+85),12,fill=rgb(palette['border']))
  d.rounded_rectangle((5,y,90,y+80),12,fill=rgb(panel),outline=highlight,width=2)
  d.line((19,y,76,y),fill=rgb(mint),width=2)
  b.paste(a,((96-a.width)//2,y+40-a.height//2),a)
  if u>.35:
   r=round(6*u);x=81;z=y+9
   d.line((x-r,z,x+r,z),fill=rgb(palette['colors']['color4']),width=2);d.line((x,z-r,x,z+r),fill=rgb(palette['colors']['color4']),width=2)
  fs.append(b)
 fs[0].save(out/(n+'.gif'),save_all=True,append_images=fs[1:],duration=80,loop=0)
print(f'<img src="assets/gif/icons/{n}/{n}.gif" width="54" height="54" alt="{n}">')
