"""Genera el perfil desde config.json y los fragmentos de content/."""
import argparse
from hashlib import sha256
from html import escape
from html.parser import HTMLParser
import json
from pathlib import Path
import re
import subprocess
import sys
from tempfile import NamedTemporaryFile, TemporaryDirectory
from urllib.parse import unquote, urlsplit

from dock import render_dock
from generate_theme import BUTTONS, desktop_css, window_svg
from preview import MARKDOWN, preview_html
from profile_config import read_profile
from readme_theme import apply_theme
from theme import ROOT, resolve_theme

TOKEN = re.compile(r"\{\{([a-z_]+)\}\}")
MANIFEST = Path("assets/.profile-build.json")


def read(path):
    return (ROOT / path).read_text(encoding="utf-8")


def fill(template, values, origin):
    def substitute(match):
        key = match[1]
        if key not in values:
            raise ValueError(f"{origin}: variable desconocida {key!r}")
        return values[key]

    return TOKEN.sub(substitute, template)


def content_values(profile, stats):
    values = {key: escape(value) for key, value in profile.items()}
    values["website_about"] = (
        f'<p align="center"><a href="{values["website"]}">{values["website_label"]} ↗</a></p>'
        if profile["website"] else ""
    )
    login = profile["github"]
    calendar = f"https://github.com/{login}?tab=overview"
    card = Path("assets/stats/activity.svg")

    if stats["mode"] == "external":
        values["streak_card"] = fill(read("templates/streak.html").rstrip("\n"), values, "templates/streak.html")
    elif (ROOT / card).is_file() and f"<!-- github: {login.lower()} -->" in read(card):
        values["streak_card"] = (
            f'<p align="center"><a href="{calendar}"><img src="{card.as_posix()}" '
            'width="620" alt="GitHub contributions and streak"></a></p>'
        )
    else:
        values["streak_card"] = f'<p align="center"><a href="{calendar}">GitHub contribution calendar ↗</a></p>'
    return values


def render_profile(settings, palette):
    profile = settings["profile"]
    values = content_values(profile, settings["stats"])
    rows = []
    section_assets = {}
    stock_windows = json.loads(read("templates/defaults.json"))["windows"]
    for row in settings["layout"]:
        keys = row["windows"]
        columns = len(keys) == 2
        widths = row.get("widths", [50, 50] if columns else [100])
        panels = []
        for key, width in zip(keys, widths):
            window = settings["windows"][key]
            if window.get("type") == "dock":
                section, buttons = render_dock(
                    key, window["variant"], window["buttons"], palette,
                    size=window.get("size", "medium"), width_percent=width,
                )
                section_assets.update(buttons)
            else:
                title = fill(window["title"], profile, f"windows.{key}.title")
                path = Path(f"assets/windows/{key}.svg")
                section_assets[path] = window_svg(
                    title, palette, window.get("color", "color1"),
                    max(240, width * 10) if columns else 1000,
                    size=window.get("size", "medium"), columns=columns,
                )
                section = f'<img src="{path.as_posix()}" width="100%" alt="{escape(title)}">'
                if source := window.get("content"):
                    content = fill(read(source), values, source).strip("\n")
                    if content:
                        stock = source == stock_windows.get(key, {}).get("content")
                        if columns and not stock:
                            content = MARKDOWN.render(content).rstrip("\n")
                        separator = "\n" if columns and content.startswith("<") else "\n\n"
                        section += separator + content
            panels.append(f'<td width="{width}%" valign="top">\n{section}\n</td>' if columns else section)

        if columns:
            rows.append('<table width="100%">\n<tr>\n' + "\n".join(panels) + '\n</tr>\n</table>')
        else:
            rows.append(panels[0])

    return apply_theme("\n\n".join(rows) + "\n", palette), section_assets


class References(HTMLParser):
    def __init__(self):
        super().__init__()
        self.paths = []

    def handle_starttag(self, tag, attrs):
        self.paths.extend(value for key, value in attrs if key in {"src", "href"} and value)
        if tag == "source":
            self.paths.extend(
                value for key, value in attrs
                if key == "srcset" and value
                and re.fullmatch(r"(?:\.\./)?assets/buttons/[^\s,]+\.svg", value)
            )


def validate_references(html, origin, planned):
    refs = References()
    refs.feed(html)
    for url in refs.paths:
        parts = urlsplit(url)
        if parts.scheme or parts.netloc or not parts.path:
            continue
        path = (ROOT / origin.parent / unquote(parts.path)).resolve()
        if not path.is_relative_to(ROOT):
            raise ValueError(f"{origin}: ruta fuera del proyecto: {url}")
        if path.relative_to(ROOT) not in planned and not path.exists():
            raise ValueError(f"{origin}: ruta inexistente: {url}")


def icon_inputs(palette):
    files = sorted((ROOT / "assets/icons").glob("*.svg"))
    style = {key: palette[key] for key in ("desk", "panel", "border", "mint")}
    style["spark"] = palette["colors"]["color4"]
    settings = json.dumps(style, sort_keys=True).encode()
    script = (ROOT / "scripts/icon.py").read_bytes()
    for position, source in enumerate(files):
        target = Path(f"assets/gif/icons/{source.stem}/{source.stem}.gif")
        fingerprint = sha256(settings + script + str(position).encode() + b"\0" + source.read_bytes())
        yield position, source, target, fingerprint.hexdigest()


def read_manifest():
    if not (ROOT / MANIFEST).is_file():
        return {}
    return json.loads(read(MANIFEST))


def pending_icons(entries, manifest):
    for position, source, target, fingerprint in entries:
        current = ROOT / target
        previous = manifest.get(target.as_posix(), {})
        if (previous.get("input") != fingerprint or not current.is_file()
                or previous.get("output") != sha256(current.read_bytes()).hexdigest()):
            yield position, source


def generate_assets(work, palette, entries, manifest):
    def run_script(name, *args):
        subprocess.run([sys.executable, str(ROOT / "scripts" / name), *args], cwd=work, check=True)

    for name, (title, icon, role) in BUTTONS.items():
        run_script("ui.py", "button", name, title, "--icon", icon, "--color", palette["colors"][role])
    for position, source in pending_icons(entries, manifest):
        run_script("icon.py", str(source), source.stem, "--position", str(position))


def write_if_changed(relative, data):
    target = ROOT / relative
    if target.is_file() and target.read_bytes() == data:
        return False
    target.parent.mkdir(parents=True, exist_ok=True)
    mode = target.stat().st_mode & 0o777 if target.exists() else 0o644
    with NamedTemporaryFile(dir=target.parent, delete=False) as output:
        staged = Path(output.name)
        try:
            output.write(data)
            output.close()
            staged.chmod(mode)
            staged.replace(target)
        finally:
            staged.unlink(missing_ok=True)
    return True


def build(check=False, readme_only=False):
    settings = read_profile()
    palette = resolve_theme()
    readme, section_assets = render_profile(settings, palette)
    preview = preview_html(readme, settings["profile"]["brand"])
    docs = {Path("README.md"): readme, Path("preview/index.html"): preview}
    entries = list(icon_inputs(palette))
    planned = {
        *section_assets, Path("preview/desktop.css"),
        *(Path(f"assets/buttons/{name}.svg") for name in BUTTONS),
        *(target for _, _, target, _ in entries),
    } if not readme_only else set()
    validate_references(MARKDOWN.render(readme), Path("README.md"), planned)
    validate_references(preview, Path("preview/index.html"), planned)
    if check:
        print("Configuración, distribución y rutas válidas.")
        return

    outputs = {path: value.encode() for path, value in docs.items()}
    if not readme_only:
        with TemporaryDirectory() as directory:
            work = Path(directory)
            generate_assets(work, palette, entries, read_manifest())
            outputs.update({p: svg.encode() for p, svg in section_assets.items()})
            outputs[Path("preview/desktop.css")] = desktop_css(palette).encode()
            for path in work.rglob("*.svg"):
                outputs[path.relative_to(work)] = path.read_bytes()
            manifest = {}
            for _, _, target, fingerprint in entries:
                generated = work / target
                data = generated.read_bytes() if generated.is_file() else (ROOT / target).read_bytes()
                if generated.is_file():
                    outputs[target] = data
                manifest[target.as_posix()] = {"input": fingerprint, "output": sha256(data).hexdigest()}
            outputs[MANIFEST] = (json.dumps(manifest, indent=2, sort_keys=True) + "\n").encode()

    modified = [path.as_posix() for path, data in outputs.items() if write_if_changed(path, data)]
    print("Archivos actualizados: " + ", ".join(modified) if modified else "Sin cambios.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    modes = parser.add_mutually_exclusive_group()
    modes.add_argument("--check", action="store_true", help="Valida sin escribir")
    modes.add_argument("--readme-only", action="store_true", help="Actualiza README y vista previa con los recursos existentes")
    modes.add_argument("--needs-ffmpeg", action="store_true", help="Indica si hay iconos que regenerar")
    args = parser.parse_args()
    try:
        if args.needs_ffmpeg:
            needs_ffmpeg = next(pending_icons(icon_inputs(resolve_theme()), read_manifest()), None) is not None
            print("true" if needs_ffmpeg else "false")
        else:
            build(check=args.check, readme_only=args.readme_only)
    except (ValueError, RuntimeError, OSError, subprocess.CalledProcessError) as exc:
        parser.exit(1, f"Bruno.OS: {exc}\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
