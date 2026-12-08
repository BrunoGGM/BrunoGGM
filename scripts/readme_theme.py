"""Update only theme-dependent external service parameters in README.md."""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from theme import readable_text, resolve_theme


ROOT = Path(__file__).resolve().parent.parent
README = ROOT / "README.md"


def set_existing_param(url, name, value):
    pattern = rf"((?:\?|&amp;|&){re.escape(name)}=)[^&]*"
    return re.sub(pattern, lambda match: match.group(1) + value, url)


def get_existing_param(url, name):
    match = re.search(rf"(?:\?|&amp;|&){re.escape(name)}=([^&]*)", url)
    if not match:
        raise RuntimeError(f"Missing '{name}' parameter in stats URL")
    return "#" + match.group(1).lstrip("#")


def main():
    palette = resolve_theme()
    text = README.read_text(encoding="utf-8")
    README.write_text(apply_theme(text, palette), encoding="utf-8")


def apply_theme(text, palette):
    accents = palette["colors"]

    streak_pattern = r"https://streak-stats\.demolab\.com/\?[^\"\s<]+"
    text = re.sub(
        streak_pattern,
        lambda match: _update_streak_url(match.group(0), accents),
        text,
    )

    github_pattern = r"https://github-stats-extended\.vercel\.app/api(?:/[a-z-]+/?)?\?[^\"\s<]+"
    text = re.sub(
        github_pattern,
        lambda match: _update_github_stats_url(match.group(0), accents),
        text,
    )
    return text


def _update_streak_url(url, colors):
    background = get_existing_param(url, "background")
    return _update_params(
        url,
        {
            "ring": colors["color1"].lstrip("#"),
            "fire": colors["color2"].lstrip("#"),
            "currStreakNum": readable_text(background).lstrip("#"),
            "sideNums": readable_text(background).lstrip("#"),
            "currStreakLabel": readable_text(background).lstrip("#"),
        },
    )


def _update_github_stats_url(url, colors):
    background = get_existing_param(url, "bg_color")
    return _update_params(
        url,
        {
            "title_color": readable_text(background).lstrip("#"),
            "icon_color": colors["color2"].lstrip("#"),
        },
    )


def _update_params(url, values):
    for name, value in values.items():
        url = set_existing_param(url, name, value)
    return url


if __name__ == "__main__":
    main()
