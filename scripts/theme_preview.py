"""Generate a visual preview of every theme and variant in themes/theme.md."""
import json
import sys
from html import escape
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from theme import readable_text


ROOT = Path(__file__).resolve().parent.parent
THEMES_PATH = ROOT / "themes" / "themes.json"
THEME_MD = ROOT / "themes" / "theme.md"
THEME_ASSETS = ROOT / "assets" / "themes"
VARIANTS = ("light", "muted", "outlined")


def _validate_palette(themes):
    if not isinstance(themes, dict):
        raise RuntimeError("themes.json must contain a JSON object")

    for theme_name, theme in themes.items():
        if not isinstance(theme_name, str) or not theme_name:
            raise RuntimeError("Theme names must be non-empty strings")
        if not isinstance(theme, dict):
            raise RuntimeError(f"Theme '{theme_name}' must contain a JSON object")

        for variant_name in VARIANTS:
            if variant_name not in theme:
                raise RuntimeError(
                    f"Theme '{theme_name}' is missing variant '{variant_name}'"
                )
            palette = theme[variant_name]
            if not isinstance(palette, dict):
                raise RuntimeError(
                    f"Theme '{theme_name}/{variant_name}' must contain a JSON object"
                )
            if set(palette) != {f"color{i}" for i in range(1, 7)}:
                raise RuntimeError(
                    f"Theme '{theme_name}/{variant_name}' must contain color1 through color6"
                )


def _render_swatch(x, y, width, height, label, value, outlined):
    if outlined:
        background = value["background"]
        accent = value["accent"]
        text = readable_text(background)
        return (
            f'<rect x="{x}" y="{y}" width="{width}" height="{height}" rx="7" fill="{background}" stroke="{accent}" stroke-width="2"/>'
            f'<text x="{x + width / 2:.0f}" y="{y + 14}" text-anchor="middle" fill="{accent}" font-size="9" font-weight="700">{escape(label)}</text>'
            f'<text x="{x + width / 2:.0f}" y="{y + 29}" text-anchor="middle" fill="{text}" font-size="8">{escape(accent)}</text>'
        )

    text = readable_text(value)
    return (
        f'<rect x="{x}" y="{y}" width="{width}" height="{height}" rx="7" fill="{value}"/>'
        f'<text x="{x + width / 2:.0f}" y="{y + 14}" text-anchor="middle" fill="{text}" font-size="9" font-weight="700">{escape(label)}</text>'
        f'<text x="{x + width / 2:.0f}" y="{y + 29}" text-anchor="middle" fill="{text}" font-size="8">{escape(value)}</text>'
    )


def _render_theme_svg(theme_name, variants):
    width = 360
    height = 390
    swatch_width = 106
    swatch_height = 38
    svg = [
        '<svg xmlns="http://www.w3.org/2000/svg"',
        f' viewBox="0 0 {width} {height}" width="{width}" height="{height}"',
        ' role="img">',
        f'<title>{escape(theme_name)} theme preview</title>',
        '<rect width="100%" height="100%" rx="12" fill="#111827"/>',
        f'<text x="18" y="28" fill="#F8FAFC" font-family="ui-monospace, monospace" font-size="18" font-weight="700">{escape(theme_name)}</text>',
    ]

    for row, variant_name in enumerate(VARIANTS):
        palette = variants[variant_name]
        y_origin = 44 + row * 112
        x_origin = 18
        svg.append(
            f'<text x="{x_origin}" y="{y_origin}" fill="#CBD5E1" font-family="ui-monospace, monospace" font-size="12">{escape(variant_name)}</text>'
        )
        for index, (label, value) in enumerate(palette.items()):
            column = index % 3
            color_row = index // 3
            x = x_origin + column * (swatch_width + 6)
            y = y_origin + 10 + color_row * (swatch_height + 6)
            svg.append(
                _render_swatch(
                    x,
                    y,
                    swatch_width,
                    swatch_height,
                    label,
                    value,
                    variant_name == "outlined",
                )
            )

    svg.append("</svg>")
    return "\n".join(svg)


def main():
    try:
        themes = json.loads(THEMES_PATH.read_text(encoding="utf-8"))
    except FileNotFoundError as exc:
        raise RuntimeError(f"Missing theme file: {THEMES_PATH}") from exc
    except json.JSONDecodeError as exc:
        raise RuntimeError(f"Invalid JSON in {THEMES_PATH}: {exc}") from exc

    _validate_palette(themes)
    THEME_ASSETS.mkdir(parents=True, exist_ok=True)

    lines = [
        "# Theme preview",
        "",
        "Vista previa de todas las paletas disponibles en `themes/themes.json`.",
        "",
        "Cada tema incluye las variantes `light`, `muted` y `outlined`. "
        "Las variantes outline muestran el color de fondo y el acento.",
        "",
    ]

    theme_items = list(themes.items())
    for start in range(0, len(theme_items), 2):
        lines.append('<table width="100%">')
        lines.append("<tr>")
        for theme_name, variants in theme_items[start:start + 2]:
            asset = THEME_ASSETS / f"{theme_name}.svg"
            asset.write_text(
                _render_theme_svg(theme_name, variants),
                encoding="utf-8",
            )
            lines.extend([
                '<td width="50%" align="center" valign="top">',
                f'<img src="../assets/themes/{theme_name}.svg" '
                f'alt="{escape(theme_name)} theme preview" width="360">',
                "</td>",
            ])
        lines.extend(["</tr>", "</table>", ""])

    THEME_MD.write_text("\n".join(lines), encoding="utf-8")
    print(f"Generated {len(themes)} theme previews in themes/theme.md")


if __name__ == "__main__":
    try:
        main()
    except RuntimeError as exc:
        raise SystemExit(str(exc))
