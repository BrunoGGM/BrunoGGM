"""Update only theme-dependent external service parameters in README.md."""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from theme import resolve_theme


ROOT = Path(__file__).resolve().parent.parent
README = ROOT / "README.md"


def param(url, name, value):
    pattern = rf"((?:\?|&amp;|&){re.escape(name)}=)[^&#]*"
    if re.search(pattern, url):
        return re.sub(pattern, lambda match: match.group(1) + value, url)
    separator = "&amp;" if "?" in url else "?"
    return url + separator + name + "=" + value


def main():
    palette = resolve_theme()
    text = README.read_text(encoding="utf-8")
    panel = palette["panel"].lstrip("#")
    ring = palette["colors"]["color1"].lstrip("#")
    fire = palette["colors"]["color2"].lstrip("#")
    side = palette["colors"]["color4"].lstrip("#")
    link = palette["colors"]["color5"].lstrip("#")
    ink = palette["ink"].lstrip("#")
    border = palette["border"].lstrip("#")

    streak_pattern = r"https://streak-stats\.demolab\.com/\?[^\"\s<]+"
    text, count = re.subn(
        streak_pattern,
        lambda match: param(
            param(
                param(
                    param(
                        param(
                            param(
                                param(
                                    param(
                                        param(match.group(0), "background", panel),
                                        "ring", ring,
                                    ),
                                    "fire", fire,
                                ),
                                "currStreakNum", fire,
                            ),
                            "sideNums", side,
                        ),
                        "currStreakLabel", ring,
                    ),
                    "sideLabels", ink,
                ),
                "dates", link,
            ),
            "stroke", border,
        ),
        text,
        count=1,
    )

    github_pattern = r"https://github-stats-extended\.vercel\.app/api(?:/[a-z-]+)?\?[^\"\s<]+"
    text = re.sub(
        github_pattern,
        lambda match: param(
            param(
                param(
                    param(
                        param(match.group(0), "bg_color", panel),
                        "title_color",
                        ring if "top-langs" not in match.group(0) else side,
                    ),
                    "text_color", ink,
                ),
                "icon_color", fire,
            ),
            "hide_border", "true",
        ),
        text,
    )
    README.write_text(text, encoding="utf-8")


if __name__ == "__main__":
    main()
