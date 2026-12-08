"""Regenera la vista previa local a partir del README."""
import argparse
from html import escape
from pathlib import Path
import re

from markdown_it import MarkdownIt

from profile_config import read_profile
from theme import ROOT

MARKDOWN = MarkdownIt("commonmark", {"html": True}).enable("table")


def preview_html(readme, brand):
    body = MARKDOWN.render(readme)
    body = re.sub(
        r'(?P<attr>src|srcset|href)="(?P<path>(?:assets|docs|themes|content)/[^"]+)"',
        r'\g<attr>="../\g<path>"',
        body,
    )
    return (
        '<!doctype html><html lang="en"><head><meta charset="utf-8">'
        '<meta name="viewport" content="width=device-width,initial-scale=1">'
        f'<title>{escape(brand)}</title><link rel="stylesheet" href="desktop.css">'
        f'</head><body><main>{body}</main></body></html>\n'
    )


if __name__ == "__main__":
    argparse.ArgumentParser(description=__doc__).parse_args()
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    (ROOT / "preview/index.html").write_text(
        preview_html(readme, read_profile()["profile"]["brand"]), encoding="utf-8"
    )
