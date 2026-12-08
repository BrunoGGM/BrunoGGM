"""Update only theme-dependent external service parameters in README.md."""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from theme import resolve_theme


ROOT = Path(__file__).resolve().parent.parent
README = ROOT / "README.md"


def set_existing_param(url, name, value):
    pattern = rf"((?:\?|&amp;|&){re.escape(name)}=)[^&]*"
    return re.sub(pattern, lambda match: match.group(1) + value, url)


def main():
    palette = resolve_theme()
    text = README.read_text(encoding="utf-8")
    ring = palette["colors"]["color1"].lstrip("#")
    fire = palette["colors"]["color2"].lstrip("#")
    side = palette["colors"]["color4"].lstrip("#")

    streak_pattern = r"https://streak-stats\.demolab\.com/\?[^\"\s<]+"
    text = re.sub(
        streak_pattern,
        lambda match: _update_params(
            match.group(0),
            {
                "ring": ring,
                "fire": fire,
                "currStreakNum": fire,
                "sideNums": side,
                "currStreakLabel": ring,
            },
        ),
        text,
    )

    github_pattern = r"https://github-stats-extended\.vercel\.app/api(?:/[a-z-]+/?)?\?[^\"\s<]+"
    text = re.sub(
        github_pattern,
        lambda match: _update_params(
            match.group(0),
            {
                "title_color": side if "top-langs" in match.group(0) else ring,
                "icon_color": fire,
            },
        ),
        text,
    )
    README.write_text(text, encoding="utf-8")


def _update_params(url, values):
    for name, value in values.items():
        url = set_existing_param(url, name, value)
    return url


if __name__ == "__main__":
    main()
