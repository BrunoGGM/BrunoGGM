"""Dibuja accesos individuales que forman una bandeja continua."""
from collections.abc import Sequence
from html import escape
from pathlib import Path
import re
import xml.etree.ElementTree as ET

from theme import ROOT, blend, readable_text

SVG = "http://www.w3.org/2000/svg"
VARIANTS = ("floating", "taskbar")
SIZES = {"small": 0.83, "medium": 1.0, "large": 1.35}
TASKBAR_SIZES = {**SIZES, "medium": 1.15, "large": 1.70}
TASKBAR_WIDTHS = ((700, 280), (1050, 400))


def size_scale(variant, size):
    return (TASKBAR_SIZES if variant == "taskbar" else SIZES)[size]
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


def icon_markup(icon, color, x, y, size, *, linkedin_style="badge"):
    source = icon_source(icon)
    if source is None:
        glyph = GLYPHS[icon]
        if icon == "linkedin" and linkedin_style == "accent":
            glyph = glyph.replace('fill="#142032"', f'fill="{color}"').replace(
                'fill="#FFFFFF"', f'fill="{readable_text(color)}"'
            )
        elif icon == "linkedin" and linkedin_style == "outline":
            glyph = glyph.replace('fill="#142032" stroke="none"', 'fill="none"').replace(
                'fill="#FFFFFF"', f'fill="{color}"'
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
        return 58, 64, show_label
    return (max(60, 34 + 7 * len(button["label"])) if show_label else 46), 42, show_label


def render_button(button, variant, palette, *, size="medium", first=True, last=True, viewport=None):
    width, height, show_label = button_dimensions(button, variant)
    tone = button.get("color", "neutral" if button["icon"] == "github" else "color1")
    surface = palette["panel"]
    ink = palette["ink"]
    border = blend(surface, ink, 0.22)
    accent = palette["colors"].get(tone, tone) if tone != "neutral" else ink
    outlined = palette["variant"] == "outlined"
    button_background = palette["backgrounds"].get(tone, surface)
    button_stroke = accent if outlined and tone != "neutral" else border
    corners = 8 if variant == "floating" else 5
    left = 0.5 if first else -corners
    right = width - 0.5 if last else width + corners
    tray = (
        f'<rect x="{left}" y="0.5" width="{right-left}" height="{height-1}" '
        f'rx="{corners}" fill="{surface}" stroke="{border}"/>'
    )
    label = escape(button["label"])
    active = button.get("active", False)

    if variant == "floating":
        if outlined:
            tile_color = button_background
            tile_outline = f' stroke="{button_stroke}"'
            glyph_color = accent if tone != "neutral" else readable_text(tile_color)
        else:
            tile_color = palette["desk"] if tone == "neutral" else accent
            tile_outline = ""
            glyph_color = readable_text(tile_color)
        tile = f'<rect x="10" y="8" width="38" height="38" rx="6" fill="{tile_color}"{tile_outline}/>'
        glyph = icon_markup(
            button["icon"], glyph_color, 29, 27, 32,
            linkedin_style="outline" if outlined else "badge",
        )
        dot = (
            f'<circle class="dock-active" cx="29" cy="{50 if show_label else 54}" r="1.6" fill="{palette["mint"]}"/>'
            if active else ""
        )
        max_length = min(48, 5.4 * len(button["label"]))
        label_markup = (
            f'<text x="29" y="60" font-size="8" text-anchor="middle" '
            f'textLength="{max_length}" lengthAdjust="spacingAndGlyphs">{label}</text>'
            if show_label else ""
        )
        art = tile + glyph + dot + label_markup
    else:
        frame = (
            f'<rect x="4" y="4" width="{width-8}" height="{height-8}" rx="4" '
            f'fill="{button_background}" stroke="{button_stroke}"/>'
            if first or outlined else ""
        )
        glyph_x = 17 if show_label else width / 2
        glyph = icon_markup(
            button["icon"], accent, glyph_x, 21, 22,
            linkedin_style="outline" if outlined else "accent",
        )
        label_color = readable_text(button_background) if outlined else ink
        label_markup = (
            f'<text x="30" y="25" font-size="11" fill="{label_color}">{label}</text>'
            if show_label else ""
        )
        divider = f'<path d="M{width-1} 10v22" stroke="{border}"/>' if not last and not outlined else ""
        custom_accent = (
            f'<path d="M{glyph_x-5} 34h10" stroke="{accent}" stroke-width="1.5"/>'
            if button["icon"] not in BUILTIN_ICONS and not outlined and not active else ""
        )
        indicator = (
            f'<path class="dock-active" d="M{width / 2 - 7:g} 35h14" '
            f'stroke="{palette["mint"]}" stroke-width="2" stroke-linecap="round"/>'
            if active else ""
        )
        art = frame + glyph + label_markup + divider + custom_accent + indicator

    scale = size_scale(variant, size)
    display_width, display_height = viewport or (round(width * scale), round(height * scale))
    return (
        f'<svg xmlns="{SVG}" width="{display_width}" height="{display_height}" '
        f'viewBox="0 0 {width} {height}">'
        f'<title>{label}</title>{tray}'
        f'<g fill="{ink}" font-family="monospace" font-weight="bold">{art}</g></svg>\n'
    )


def render_dock(key, variant, buttons: Sequence[dict], palette, *, size="medium", width_percent=100):
    assets = {}
    links = []
    max_width = (300 if variant == "floating" else 350) * width_percent / 100
    native_width = sum(button_dimensions(button, variant)[0] for button in buttons)
    scale = size_scale(variant, size) * min(1, max_width / native_width)
    display_width = native_width * scale
    breakpoints = (
        [(screen, limit) for screen, limit in TASKBAR_WIDTHS if display_width > limit]
        if variant == "taskbar" else []
    )
    for index, button in enumerate(buttons):
        path = Path(f'assets/buttons/{key}/{button["id"]}.svg')
        width, height, _ = button_dimensions(button, variant)
        position = {"first": index == 0, "last": index == len(buttons) - 1}

        def dimensions(factor):
            return max(1, round(width * factor)), max(1, round(height * factor))

        box = dimensions(scale)
        assets[path] = render_button(
            button, variant, palette, size=size, viewport=box if breakpoints else None, **position
        )
        sources = []
        for screen, limit in breakpoints:
            compact = path.with_name(f"{path.stem}-max{screen}.svg")
            assets[compact] = render_button(
                button, variant, palette, size=size, viewport=dimensions(limit / native_width), **position
            )
            sources.append(f'<source media="(max-width: {screen}px)" srcset="{compact.as_posix()}">')
        href = escape(button["href"])
        label = escape(button["label"])
        accessible_label = f"{label} (active)" if button.get("active", False) else label
        dimensions_attr = "" if sources else f' width="{box[0]}" height="{box[1]}"'
        img = f'<img src="{path.as_posix()}"{dimensions_attr} alt="{accessible_label}" title="{label}">'
        if sources:
            img = "<picture>" + "".join(sources) + img + "</picture>"
        links.append(f'<a href="{href}">{img}</a>')
    return '<p class="bruno-dock" align="center">' + "".join(links) + "</p>", assets
