"""Dibuja accesos individuales que forman una bandeja continua."""
from collections.abc import Sequence
from html import escape
from pathlib import Path
import re
import xml.etree.ElementTree as ET

from theme import ROOT, blend, readable_text

SVG = "http://www.w3.org/2000/svg"
VARIANTS = ("floating", "taskbar")
GLYPHS = {
    "web": '<circle r="14"/><ellipse rx="6" ry="14"/><path d="M-14 0H14M-11 -8H11M-11 8H11"/>',
    "linkedin": (
        '<rect x="-15" y="-15" width="30" height="30" rx="4" fill="#142032" stroke="none"/>'
        '<text x="0" y="8" fill="#FFFFFF" font-family="sans-serif" font-weight="bold" '
        'font-size="24" text-anchor="middle" stroke="none">in</text>'
    ),
    "folder": '<path d="M-15 11V-12H-3L1 -7H15V11ZM-15 -3H15"/>',
    "pulse": '<path d="M-17 0H-8L-4 -12L3 12L8 0H17"/>',
    "terminal": '<path d="M-12 -9L-3 0L-12 9M0 9H14"/>',
}
BUILTIN_ICONS = {"github", *GLYPHS}


def icon_source(icon):
    """Valida y devuelve el logo SVG para los iconos definidos en archivo."""
    if icon in GLYPHS:
        return None
    if icon == "github":
        path = ROOT / "assets/icons/github.svg"
    else:
        relative = Path(icon)
        allowed = ROOT / "assets/dock/icons"
        path = (ROOT / relative).resolve()
        if (relative.is_absolute() or relative.suffix.lower() != ".svg"
                or not path.is_relative_to(allowed) or not path.is_file()):
            raise ValueError("usa un icono incluido o un archivo SVG en assets/dock/icons/")
    try:
        root = ET.parse(path).getroot()
    except (ET.ParseError, OSError) as exc:
        raise ValueError(f"no se pudo leer el SVG {icon!r}: {exc}") from exc
    if root.tag not in (f"{{{SVG}}}svg", "svg"):
        raise ValueError("el archivo debe contener un elemento svg")
    if "viewBox" not in root.attrib:
        dimensions = [re.fullmatch(r"([0-9]+(?:\.[0-9]+)?)(?:px)?", root.get(key, ""))
                      for key in ("width", "height")]
        if not all(dimensions) or any(float(part[1]) <= 0 for part in dimensions):
            raise ValueError("el SVG necesita viewBox o ancho y alto en píxeles")
        root.set("viewBox", f"0 0 {dimensions[0][1]} {dimensions[1][1]}")
    for element in root.iter():
        tag = element.tag.split("}")[-1]
        if tag in {"script", "foreignObject", "image", "a"} or any(
            key.split("}")[-1].lower().startswith("on")
            or (key.split("}")[-1] == "href" and not value.startswith("#"))
            for key, value in element.attrib.items()
        ):
            raise ValueError("el SVG debe ser autónomo y no contener scripts ni enlaces externos")
    return root


def icon_markup(icon, color, x, y, size, *, filled_linkedin=False):
    source = icon_source(icon)
    if source is None:
        glyph = GLYPHS[icon]
        if icon == "linkedin" and filled_linkedin:
            glyph = glyph.replace('fill="#142032"', f'fill="{color}"').replace(
                'fill="#FFFFFF"', f'fill="{readable_text(color)}"'
            )
        return (
            f'<g transform="translate({x} {y}) scale({size / 36:.3f})" '
            f'fill="none" stroke="{color}" stroke-width="2.7" '
            f'stroke-linecap="round" stroke-linejoin="round">{glyph}</g>'
        )
    source.attrib.update({
        "x": str(x - size / 2), "y": str(y - size / 2),
        "width": str(size), "height": str(size),
    })
    if icon == "github":
        source.set("fill", color)
    return ET.tostring(source, encoding="unicode")


def button_dimensions(button, variant):
    """Un lienzo de alto fijo, con espacio opcional para la etiqueta."""
    show_label = button.get("show_label", variant == "taskbar")
    if variant == "floating":
        return 64, 77, show_label
    return (max(64, 42 + 7 * len(button["label"])) if show_label else 56), 50, show_label


def render_button(button, variant, palette, *, first=True, last=True):
    width, height, show_label = button_dimensions(button, variant)
    tone = button.get("color", "neutral" if button["icon"] == "github" else "color1")
    ink = palette["ink"]
    surface = blend(palette["panel"], ink, 0.07)
    border = blend(surface, ink, 0.21)
    accent = palette["colors"].get(tone, tone) if tone != "neutral" else ink
    corners = 13 if variant == "floating" else 6
    left = 1 if first else -corners
    right = width - 1 if last else width + corners
    tray = (
        f'<rect x="{left}" y="1" width="{right-left}" height="{height-2}" '
        f'rx="{corners}" fill="{surface}" stroke="{border}" stroke-width="1.5"/>'
    )
    label = escape(button["label"])

    if variant == "floating":
        tile_color = blend(surface, ink, 0.09) if tone == "neutral" else accent
        tile = f'<rect x="11" y="8" width="42" height="42" rx="9" fill="{tile_color}"/>'
        glyph = icon_markup(button["icon"], readable_text(tile_color), 32, 29, 31)
        dot = f'<circle cx="32" cy="{54 if show_label else 62}" r="2.6" fill="{palette["mint"]}"/>'
        max_length = min(54, 6 * len(button["label"]))
        label_markup = (
            f'<text x="32" y="68" font-size="9" text-anchor="middle" '
            f'textLength="{max_length}" lengthAdjust="spacingAndGlyphs">{label}</text>'
            if show_label else ""
        )
        art = tile + glyph + dot + label_markup
    else:
        bevel = f'<path d="M{4 if first else 0} 4H{width - (4 if last else 0)}" stroke="{border}"/>'
        start = (
            f'<rect x="7" y="8" width="{width-14}" height="34" rx="4" '
            f'fill="{palette["panel"]}" stroke="{border}"/>'
            if first else ""
        )
        glyph = icon_markup(
            button["icon"], accent, 21 if show_label else width / 2, 25, 25, filled_linkedin=True
        )
        label_markup = f'<text x="39" y="29" font-size="11">{label}</text>' if show_label else ""
        divider = f'<path d="M{width-1} 12v26" stroke="{border}"/>' if not last else ""
        custom_accent = (
            f'<path d="M{15 if show_label else width / 2 - 6} 41h12" stroke="{accent}" stroke-width="2"/>'
            if button["icon"] not in BUILTIN_ICONS else ""
        )
        art = bevel + start + glyph + label_markup + divider + custom_accent

    return (
        f'<svg xmlns="{SVG}" width="{width}" height="{height}" viewBox="0 0 {width} {height}">'
        f'<title>{label}</title>{tray}'
        f'<g fill="{ink}" font-family="monospace" font-weight="bold">{art}</g></svg>\n'
    )


def render_dock(key, variant, buttons: Sequence[dict], palette, *, width_percent=100):
    assets = {}
    links = []
    max_width = (280 if variant == "floating" else 350) * width_percent / 100
    native_width = sum(button_dimensions(button, variant)[0] for button in buttons)
    scale = min(1, max_width / native_width)
    for index, button in enumerate(buttons):
        path = Path(f'assets/buttons/{key}/{button["id"]}.svg')
        width, height, _ = button_dimensions(button, variant)
        assets[path] = render_button(
            button, variant, palette, first=index == 0, last=index == len(buttons) - 1
        )
        href = escape(button["href"])
        label = escape(button["label"])
        links.append(
            f'<a href="{href}"><img src="{path.as_posix()}" width="{max(1, round(width * scale))}" '
            f'height="{max(1, round(height * scale))}" alt="{label}" title="{label}"></a>'
        )
    return '<p class="bruno-dock" align="center">' + "".join(links) + "</p>", assets
