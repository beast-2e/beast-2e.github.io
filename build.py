from __future__ import annotations

import argparse
import re
import shutil
import subprocess
import sys
import tomllib
from pathlib import Path
from typing import Any, TypedDict

from jinja2 import Environment, FileSystemLoader, select_autoescape

ROOT = Path.cwd()
DEFAULT_OUT = ROOT / "out"
DATA = ROOT / "data"
TEMPLATES = ROOT / "templates"

STATIC_DIRS = ("images",)

NAV_ITEMS: list[tuple[str, str]] = [
    ("beasties.html", "Beasties"),
    ("quotes.html", "Quotes"),
    ("waffles.html", "Waffles"),
    ("nertz.html", "Nertz"),
]

ATHENA_HOST = "athena.dialup.mit.edu"
ATHENA_DIR = "/mit/beast/www"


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
    }

    if out_dir.exists():
        shutil.rmtree(out_dir)
    out_dir.mkdir()

    for dirname in STATIC_DIRS:
        shutil.copytree(ROOT / dirname, out_dir / dirname)

    for name, context in pages.items():
        rendered = env.get_template(name).render(
            nav_items=NAV_ITEMS, **context
        )
        (out_dir / name).write_text(rendered)
        print(f"built {name}")


def serve(out_dir: Path) -> None:
    print(f"Serving {out_dir} at http://localhost:8000...")
    subprocess.run(
        [sys.executable, "-m", "http.server", "--directory", str(out_dir)]
    )


def deploy(out_dir: Path, *, dry_run: bool) -> None:
    result = subprocess.run(
        ["git", "config", "beast.athenaUser"],
        check=False,
        capture_output=True,
        text=True,
    )
    kerb = result.stdout.strip()
    host = f"{kerb}@{ATHENA_HOST}" if kerb else ATHENA_HOST

    command = [
        "rsync",
        "-av",
        "--delete",
        *(["--dry-run"] if dry_run else []),
        f"{out_dir}/",
        f"{host}:{ATHENA_DIR}/",
    ]
    print(" ".join(command))
    subprocess.run(command, check=True)
    print("Succesfully deployed to www.mit.edu/~beast.")


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Build and deploy the Beast website"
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
    parser.add_argument(
        "--deploy",
        action="store_true",
        help="copy the output directory to the Athena locker after building",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="with --deploy: rsync without copying",
    )
    args = parser.parse_args()

    build(args.out)

    if args.serve:
        serve(args.out)
    if args.deploy:
        deploy(args.out, dry_run=args.dry_run)


if __name__ == "__main__":
    main()
