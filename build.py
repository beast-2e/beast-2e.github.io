from __future__ import annotations

import argparse
import functools
import re
import shutil
import tomllib
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any, TypedDict

from jinja2 import Environment, FileSystemLoader, select_autoescape

ROOT = Path.cwd()
DEFAULT_OUT = ROOT / "out"
DATA = ROOT / "data"
TEMPLATES = ROOT / "templates"
PUBLIC = ROOT / "public"

NAV_ITEMS: list[tuple[str, str]] = [
    ("beasties.html", "Beasties"),
    ("quotes.html", "Quotes"),
    ("waffles.html", "Waffles"),
    ("nertz.html", "Nertz"),
    ("events.html", "Events"),
]

LOCAL_PORT = 8000


class Beastie(TypedDict, total=False):
    headshot_src: str
    name: str
    pronouns: str
    year: str
    course: str
    bio: str
    is_alum: bool


class QuoteGroup(TypedDict):
    years: str
    quotes: list[str]


def load_toml(name: str) -> dict[str, Any]:
    with (DATA / name).open("rb") as file:
        return tomllib.load(file)


def sort_beasties(beasties: list[Beastie]) -> list[Beastie]:
    def sort_key(beastie: Beastie) -> tuple[int, int, str]:
        name = beastie.get("name", "").casefold()
        if match := re.match(r"(\d{4})", beastie.get("year", "")):
            return (0, -int(match[1]), name)
        return (1, 0, name)

    return sorted(beasties, key=sort_key)


def build(out_dir: Path) -> None:
    beasties = sort_beasties(load_toml("beasties.toml")["beasties"])
    quote_groups: list[QuoteGroup] = load_toml("quotes.toml")["quotes"]
    waffle_images: list[str] = load_toml("waffles.toml")["waffles"]

    env = Environment(
        loader=FileSystemLoader(TEMPLATES),
        autoescape=select_autoescape(("html",)),
        trim_blocks=True,
        lstrip_blocks=True,
    )

    pages: dict[str, dict[str, Any]] = {
        "index.html": {"active": None},
        "beasties.html": {
            "active": "Beasties",
            "residents": [b for b in beasties if not b.get("is_alum")],
            "alums": [b for b in beasties if b.get("is_alum")],
        },
        "quotes.html": {
            "active": "Quotes",
            "quotes": [q for group in quote_groups for q in group["quotes"]],
        },
        "waffles.html": {"active": "Waffles", "waffle_images": waffle_images},
        "nertz.html": {"active": "Nertz"},
        "events.html": {"active": "Events"},
    }

    if out_dir.exists():
        shutil.rmtree(out_dir)
    out_dir.mkdir()

    shutil.copytree(PUBLIC, out_dir, dirs_exist_ok=True)

    for name, context in pages.items():
        rendered = env.get_template(name).render(
            nav_items=NAV_ITEMS, **context
        )
        (out_dir / name).write_text(rendered)
        print(f"built {name}")


def serve(out_dir: Path) -> None:
    handler = functools.partial(
        SimpleHTTPRequestHandler, directory=str(out_dir)
    )
    with ThreadingHTTPServer(("", LOCAL_PORT), handler) as server:
        print(f"Serving files at http://localhost:{LOCAL_PORT}")
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Build and test the Beast website"
    )
    parser.add_argument(
        "--out",
        type=Path,
        default=DEFAULT_OUT,
        help="output directory (default: %(default)s)",
    )
    parser.add_argument(
        "--serve",
        action="store_true",
        help="serve the output directory on localhost:8000 after building",
    )
    args = parser.parse_args()

    build(args.out)

    if args.serve:
        serve(args.out)


if __name__ == "__main__":
    main()
