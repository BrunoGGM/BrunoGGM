"""Regenerate every theme-aware Bruno.OS asset and reference."""
import argparse
from html import escape
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from theme import readable_text, resolve_theme


ROOT = Path(__file__).resolve().parent.parent
WINDOWS = {
    "menu": ("BRUNO.OS   v1.3    /    BrunoGGM     ·     MX", 1000, 60, 27),
    "about": ("about_me.gif", 400, 48, 22),
    "profile": ("~/bruno/profile.ts", 600, 48, 22),
    "me": ("~/bruno/me.txt", 1000, 60, 27),
    "tools": ("~/toolbox", 600, 48, 22),
    "log": ("open_source.log", 400, 48, 22),
    "stats": ("~/github/stats.monitor", 1000, 60, 27),
    "dock": ("BRUNO.OS    /    shortcuts", 1000, 60, 27),
}
BUTTONS = {
    "web": ("Website", "web", "color1"),
    "linkedin": ("LinkedIn", "linkedin", "color5"),
    "repos": ("Repositories", "folder", "color4"),
    "activity": ("Activity", "pulse", "color2"),
}


def render_window(name, title, color, width, height, font_size):
    baseline = 39 if height == 60 else 31
    title_color = readable_text(color)
    svg = (
        '<svg xmlns="http://www.w3.org/2000/svg" '
        f'viewBox="0 0 {width} {height}" width="{width}" height="{height}">\n'
        f"<title>{escape(title)}</title>\n"
        f"<style>rect{{fill:{color}}}"
        f"text{{font:bold {font_size}px monospace;fill:{title_color}}}</style>\n"
        f'<rect width="100%" height="100%" rx="7"/>'
        f'<text x="16" y="{baseline}">{escape(title)}</text>'
        f'<text x="{width - 16}" y="{baseline}" text-anchor="end">_ ×</text>'
        "</svg>"
    )
    (ROOT / "assets" / "windows" / f"{name}.svg").write_text(svg, encoding="utf-8")


def regenerate():
    palette = resolve_theme()
    colors = list(palette["colors"].values())
    for index, (name, (title, width, height, font_size)) in enumerate(WINDOWS.items()):
        color = colors[index % len(colors)]
        render_window(name, title, color, width, height, font_size)
    for name, (title, icon, role) in BUTTONS.items():
        subprocess.run(
            [
                sys.executable, "scripts/ui.py", "button", name, title,
                "--icon", icon,
                "--color", palette["colors"][role],
                "--style", "dock",
                "--force",
            ],
            cwd=ROOT,
            check=True,
        )

    # Rebuild animated technology badges from their SVG source assets.
    icon_sources = sorted((ROOT / "assets" / "icons").glob("*.svg"))
    for index, source in enumerate(icon_sources):
        run_icon = subprocess.run(
            [
                sys.executable, "scripts/icon.py", str(source),
                source.stem, "--position", str(index), "--force",
            ],
            cwd=ROOT,
            capture_output=True,
            text=True,
        )
        if run_icon.returncode != 0:
            detail = run_icon.stderr.strip() or run_icon.stdout.strip()
            raise RuntimeError(f"Could not regenerate icon '{source.stem}': {detail}")

    # Rewrite README parameters before rebuilding the preview from README.
    subprocess.run([sys.executable, "scripts/readme_theme.py"], cwd=ROOT, check=True)
    subprocess.run([sys.executable, "scripts/preview.py"], cwd=ROOT, check=True)
    subprocess.run([sys.executable, "scripts/theme_preview.py"], cwd=ROOT, check=True)

    css = (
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
        "@media(max-width:740px){table,tbody,tr,td{display:block;width:100%}td{margin-bottom:18px}main{padding:10px}}\n"
    )
    (ROOT / "preview" / "desktop.css").write_text(css, encoding="utf-8")
    print(f"Generated theme: {palette['name']} / {palette['variant']}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.parse_args()
    try:
        regenerate()
    except RuntimeError as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
