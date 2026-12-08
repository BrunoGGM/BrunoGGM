"""Carga y valida las opciones de Bruno.OS."""
import json
import re
from pathlib import Path
from urllib.parse import urlsplit

from dock import SIZES, VARIANTS, icon_source
from generate_theme import WINDOW_METRICS
from theme import ROOT, load_config

ID = re.compile(r"[a-z][a-z0-9_-]{0,47}")
LOGIN = re.compile(r"[A-Za-z0-9]+(?:-[A-Za-z0-9]+)*")
COLOR_ROLES = {f"color{i}" for i in range(1, 7)}


def object_fields(value, field, allowed=None):
    if not isinstance(value, dict):
        raise ValueError(f"{field} debe ser un objeto JSON")
    unknown = value.keys() - allowed if allowed is not None else set()
    if unknown:
        raise ValueError(f"{field}.{sorted(unknown)[0]} no es un campo válido")
    return value


def line(value, field, limit, optional=False):
    if (not isinstance(value, str) or len(value) > limit
            or any(ord(char) < 32 for char in value)
            or (not optional and not value.strip())):
        raise ValueError(f"{field} debe ser texto de una línea, de hasta {limit} caracteres")
    return value


def validate_dock(dock, field):
    object_fields(dock, field, {"type", "variant", "size", "buttons"})
    if dock.get("variant") not in VARIANTS:
        raise ValueError(f"{field}.variant debe ser floating o taskbar")
    size = dock.get("size", "medium")
    if not isinstance(size, str) or size not in SIZES:
        raise ValueError(f"{field}.size debe ser small, medium o large")
    buttons = dock.get("buttons")
    if not isinstance(buttons, list) or not buttons:
        raise ValueError(f"{field}.buttons debe incluir al menos un botón")
    seen = set()
    for index, button in enumerate(buttons):
        key = f"{field}.buttons[{index}]"
        object_fields(button, key, {"id", "label", "icon", "href", "color", "show_label", "active"})
        button_id = line(button.get("id"), f"{key}.id", 48)
        if not ID.fullmatch(button_id) or button_id in seen:
            raise ValueError(f"{key}.id debe ser válido y único en el dock")
        seen.add(button_id)
        line(button.get("label"), f"{key}.label", 50)
        icon = line(button.get("icon"), f"{key}.icon", 250)
        try:
            icon_source(icon)
        except ValueError as exc:
            raise ValueError(f"{key}.icon: {exc}") from exc
        href = line(button.get("href"), f"{key}.href", 2048)
        parsed = urlsplit(href)
        if (parsed.scheme not in {"http", "https"} or not parsed.hostname or parsed.username is not None
                or any(char.isspace() for char in href)):
            raise ValueError(f"{key}.href debe ser una URL HTTP(S)")
        color = line(button.get("color", "color1"), f"{key}.color", 10)
        if color not in COLOR_ROLES | {"neutral"} and not re.fullmatch(r"#[0-9a-fA-F]{6}", color):
            raise ValueError(f"{key}.color debe ser neutral, un rol del tema o #RRGGBB")
        for field_name in ("show_label", "active"):
            if field_name in button and not isinstance(button[field_name], bool):
                raise ValueError(f"{key}.{field_name} debe ser true o false")


def read_profile():
    defaults = json.loads((ROOT / "templates/defaults.json").read_text(encoding="utf-8"))
    config = object_fields(load_config(), "config", {"theme", "variant", *defaults})
    base_profile = defaults["profile"]
    overrides = object_fields(config.get("profile", {}), "profile", base_profile.keys())
    profile = base_profile | overrides

    if "name" in overrides and "first_name" not in overrides:
        profile["first_name"] = line(profile["name"], "profile.name", 100).split()[0]
    if "website" in overrides and "website_label" not in overrides:
        url = line(profile["website"], "profile.website", 512, optional=True)
        profile["website_label"] = urlsplit(url).netloc

    for field in ("name", "first_name", "brand"):
        line(profile[field], f"profile.{field}", 100)
    line(profile["website_label"], "profile.website_label", 150, optional=True)
    login = line(profile["github"], "profile.github", 39)
    if not LOGIN.fullmatch(login):
        raise ValueError("profile.github debe ser un usuario de GitHub, sin @ ni URL")
    for field in ("website", "linkedin"):
        url = line(profile[field], f"profile.{field}", 512, optional=True)
        if url:
            parsed = urlsplit(url)
            if parsed.scheme not in {"http", "https"} or not parsed.hostname or parsed.username is not None:
                raise ValueError(f"profile.{field} debe ser una URL HTTP(S) o una cadena vacía")

    window_overrides = object_fields(config.get("windows", {}), "windows")
    windows = {key: value.copy() for key, value in defaults["windows"].items()}
    for key, value in window_overrides.items():
        if not ID.fullmatch(key):
            raise ValueError(f"ID de ventana inválido: {key!r}")
        values = object_fields(value, f"windows.{key}")
        existing = windows.get(key, {})
        selected_type = values.get("type", existing.get("type", "window"))
        if existing.get("type", "window") != selected_type:
            existing = {}
        windows[key] = existing | values | {"type": selected_type}
    content_root = (ROOT / "content").resolve()
    for key, window in windows.items():
        field = f"windows.{key}"
        if window.get("type") == "dock":
            validate_dock(window, field)
            continue
        if window.get("type", "window") != "window":
            raise ValueError(f"{field}.type debe ser window o dock")
        object_fields(window, field, {"type", "title", "content", "color", "size"})
        size = window.get("size", "medium")
        if not isinstance(size, str) or size not in WINDOW_METRICS:
            raise ValueError(f"{field}.size debe ser small, medium o large")
        line(window.get("title"), f"{field}.title", 180)
        color = line(window.get("color", "color1"), f"{field}.color", 10)
        if color not in COLOR_ROLES:
            raise ValueError(f"{field}.color debe ser un rol entre color1 y color6")
        if "content" in window:
            value = line(window["content"], f"{field}.content", 250)
            path = Path(value)
            if (path.is_absolute() or ".." in path.parts or path.suffix != ".md"
                    or not (ROOT / path).resolve().is_relative_to(content_root)
                    or not (ROOT / path).is_file()):
                raise ValueError(f"{field}.content debe apuntar a un archivo .md existente en content/: {value}")
        elif key not in defaults["windows"]:
            raise ValueError(f"{field}.content es obligatorio para una ventana nueva")

    layout = config.get("layout", defaults["layout"])
    if not isinstance(layout, list) or not layout:
        raise ValueError("layout debe ser una lista de filas")
    seen = set()
    for index, row in enumerate(layout):
        field = f"layout[{index}]"
        object_fields(row, field, {"windows", "widths"})
        keys = row.get("windows")
        if not isinstance(keys, list) or len(keys) not in (1, 2):
            raise ValueError(f"{field}.windows debe tener uno o dos IDs")
        for key in keys:
            if not isinstance(key, str) or key not in windows:
                raise ValueError(f"{field} referencia una ventana desconocida: {key!r}")
            if key in seen:
                raise ValueError(f"{field} repite la ventana {key!r}")
            seen.add(key)
        widths = row.get("widths")
        if "widths" in row and (not isinstance(widths, list) or len(widths) != len(keys)
                                or any(type(n) is not int or not 1 <= n <= 100 for n in widths)
                                or sum(widths) != 100):
            raise ValueError(f"{field}.widths debe tener un ancho por ventana y sumar 100")

    stats = defaults["stats"] | object_fields(config.get("stats", {}), "stats", {"mode"})
    if stats["mode"] not in ("external", "local"):
        raise ValueError("stats.mode debe ser external o local")
    return {"profile": profile, "windows": windows, "layout": layout, "stats": stats}
