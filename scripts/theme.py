"""Shared theme configuration and palette resolution for Bruno.OS."""
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent
CONFIG_PATH = ROOT / "config.json"
THEMES_PATH = ROOT / "themes" / "themes.json"
VARIANTS = ("light", "muted", "outlined")


def _hex(value):
    if not isinstance(value, str):
        raise RuntimeError("Theme colors must be hexadecimal strings")
    value = value.strip()
    if len(value) != 7 or not value.startswith("#"):
        raise RuntimeError(f"Invalid theme color: {value!r}")
    try:
        int(value[1:], 16)
    except ValueError as exc:
        raise RuntimeError(f"Invalid theme color: {value!r}") from exc
    return value.upper()


def _rgb(hex_color):
    value = _hex(hex_color)
    return tuple(int(value[i:i + 2], 16) for i in (1, 3, 5))


def blend(hex_color, target, amount):
    """Blend a palette color with a dark or light neutral, documented for contrast only."""
    source = _rgb(hex_color)
    target = _rgb(target)
    amount = max(0.0, min(1.0, amount))
    return "#" + "".join(
        f"{round(a + (b - a) * amount):02X}"
        for a, b in zip(source, target)
    )


def luminance(hex_color):
    channels = []
    for value in _rgb(hex_color):
        value /= 255
        channels.append(value / 12.92 if value <= 0.04045 else ((value + 0.055) / 1.055) ** 2.4)
    return 0.2126 * channels[0] + 0.7152 * channels[1] + 0.0722 * channels[2]


def readable_text(background):
    luma = luminance(background)
    contrast_black = (luma + 0.05) / 0.05
    contrast_white = 1.05 / (luma + 0.05)
    return "#000000" if contrast_black >= contrast_white else "#FFFFFF"


def load_config():
    try:
        config = json.loads(CONFIG_PATH.read_text(encoding="utf-8"))
    except FileNotFoundError as exc:
        raise RuntimeError(f"Missing configuration file: {CONFIG_PATH}") from exc
    except json.JSONDecodeError as exc:
        raise RuntimeError(f"Invalid JSON in {CONFIG_PATH}: {exc}") from exc
    if not isinstance(config, dict):
        raise RuntimeError("config.json must contain a JSON object")
    theme = config.get("theme")
    variant = config.get("variant")
    if not isinstance(theme, str) or not theme:
        raise RuntimeError("config.json is missing a valid 'theme' string")
    if not isinstance(variant, str) or not variant:
        raise RuntimeError("config.json is missing a valid 'variant' string")
    return config


def resolve_theme():
    config = load_config()
    theme_name = config["theme"]
    variant_name = config["variant"]
    try:
        themes = json.loads(THEMES_PATH.read_text(encoding="utf-8"))
    except FileNotFoundError as exc:
        raise RuntimeError(f"Missing theme file: {THEMES_PATH}") from exc
    except json.JSONDecodeError as exc:
        raise RuntimeError(f"Invalid JSON in {THEMES_PATH}: {exc}") from exc
    if not isinstance(themes, dict):
        raise RuntimeError("themes.json must contain a JSON object")
    if theme_name not in themes:
        available = ", ".join(themes)
        raise RuntimeError(f"Unknown theme '{theme_name}'. Available themes: {available}")
    theme = themes[theme_name]
    if variant_name not in theme:
        available = ", ".join(theme)
        raise RuntimeError(
            f"Unknown variant '{variant_name}' for theme '{theme_name}'. "
            f"Available variants: {', '.join(theme)}"
        )

    variant = theme[variant_name]
    if not isinstance(variant, dict) or set(variant) != {f"color{i}" for i in range(1, 7)}:
        raise RuntimeError(f"Theme '{theme_name}/{variant_name}' must contain color1 through color6")

    outlined = variant_name == "outlined"
    colors = {}
    for name, value in variant.items():
        if outlined:
            if not isinstance(value, dict) or set(value) != {"background", "accent"}:
                raise RuntimeError(
                    f"Outlined value '{name}' must contain only 'background' and 'accent'"
                )
            colors[name] = {
                "background": _hex(value["background"]),
                "accent": _hex(value["accent"]),
            }
        else:
            colors[name] = _hex(value)

    if outlined:
        accents = {name: value["accent"] for name, value in colors.items()}
        backgrounds = {name: value["background"] for name, value in colors.items()}
        panel = backgrounds["color1"]
        desk = backgrounds["color6"]
        border = accents["color5"]
    else:
        accents = colors
        panel = blend(colors["color6"], "#000000", 0.78)
        desk = blend(colors["color6"], "#000000", 0.88)
        border = blend(colors["color5"], "#000000", 0.28)

    return {
        "name": theme_name,
        "variant": variant_name,
        "raw": colors,
        "colors": accents,
        "backgrounds": backgrounds if outlined else {},
        "panel": panel,
        "desk": desk,
        "border": border,
        "ink": readable_text(panel),
        "mint": accents["color1"],
        "text": readable_text(accents["color1"]),
    }
