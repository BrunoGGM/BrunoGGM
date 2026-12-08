"""Compatibilidad con el comando de temas y recursos visuales compartidos."""
import sys
from html import escape

from theme import readable_text

BUTTONS = {
    "web": ("Website", "web", "color1"),
    "linkedin": ("LinkedIn", "linkedin", "color5"),
    "repos": ("Repositories", "folder", "color4"),
    "activity": ("Activity", "pulse", "color2"),
}


WINDOW_METRICS = {
    "small": ((44, 21, 29), (36, 17, 23)),
    "medium": ((60, 27, 39), (48, 22, 31)),
    "large": ((76, 32, 49), (61, 26, 39)),
}


def window_svg(title, palette, role, width, *, size="medium", columns=False):
    height, preferred_size, baseline = WINDOW_METRICS[size][int(columns)]
    accent = palette["colors"][role]
    if palette["variant"] == "outlined":
        background = palette["backgrounds"][role]
        frame = (
            f'<rect x="1" y="1" width="{width - 2}" height="{height - 2}" '
            f'rx="6" stroke="{accent}" stroke-width="2"/>'
        )
    else:
        background = accent
        frame = '<rect width="100%" height="100%" rx="7"/>'
    units = sum(2 if ord(char) >= 0x2E80 else 1 for char in title)
    font_size = min(preferred_size, max(1, (width - 79) * 5 // (max(1, units) * 3)))
    return (
        '<svg xmlns="http://www.w3.org/2000/svg" '
        f'viewBox="0 0 {width} {height}" width="{width}" height="{height}">\n'
        f"<title>{escape(title)}</title>\n"
        f"<style>rect{{fill:{background}}}"
        f"text{{font:bold {font_size}px monospace;fill:{readable_text(background)}}}</style>\n"
        f'{frame}<text x="16" y="{baseline}">{escape(title)}</text>'
        f'<text x="{width - 16}" y="{baseline}" text-anchor="end">_ ×</text>'
        "</svg>"
    )


def desktop_css(palette):
    return (
        ":root{color-scheme:dark;"
        f"--desk:{palette['desk']};--panel:{palette['panel']};"
        f"--ink:{palette['ink']};--mint:{palette['mint']};"
        f"--border:{palette['border']};--link:{palette['colors']['color5']}"
        "}\n"
        "*{box-sizing:border-box}\n"
        "body{margin:auto;max-width:1060px;background:var(--desk);color:var(--ink);font:17px/1.55 system-ui,sans-serif}\n"
        "main{padding:22px}\n"
        "table{width:100%;border-spacing:14px;table-layout:fixed}\n"
        "td{background:var(--panel);border:1px solid var(--border);border-radius:9px;padding:16px;vertical-align:top}\n"
        "img{max-width:100%;height:auto;vertical-align:middle}\n"
        "td>img:first-child{display:block;width:calc(100% + 32px);max-width:none;margin:-16px -16px 14px}\n"
        "a{color:var(--link);text-decoration:none}a:hover{text-decoration:underline}\n"
        "pre,code,summary{font-family:ui-monospace,monospace;color:var(--mint)}\n"
        "pre{white-space:pre-wrap;font-size:clamp(14px,1.6vw,18px)}\n"
        "summary{cursor:pointer}p{padding-inline:6px}\n"
        ".bruno-dock{display:flex;justify-content:center}\n"
        ".bruno-dock a{min-width:0;flex:0 1 auto}\n"
        "@media(max-width:740px){table,tbody,tr,td{display:block;width:100%}td{margin-bottom:18px}main{padding:10px}}\n"
    )


if __name__ == "__main__":
    from build_profile import main

    sys.exit(main())
