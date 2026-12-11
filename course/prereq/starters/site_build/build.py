"""Build the portfolio page: projects.yaml + templates/index.html.j2 -> <out_dir>/index.html.

Usage:  uv run python build.py docs      (or: make build)

Your job (T5): replace every TODO until `make check` passes. Do not change the tests.
"""

import sys
from pathlib import Path

from jinja2 import Environment, FileSystemLoader, select_autoescape  # noqa: F401  (you will use these)
from pydantic import BaseModel, ConfigDict, Field, HttpUrl

ROOT = Path(__file__).parent


class Profile(BaseModel):
    """Who you are. Done for you, as an example."""

    model_config = ConfigDict(extra="forbid")  # a typo like `headlin:` in the YAML is an error, not ignored

    name: str
    headline: str
    about: str = Field(max_length=500)
    github: str
    linkedin: HttpUrl | None = None


class Project(BaseModel):
    """One project card.

    TODO: add these fields, and forbid extra fields like Profile does:
      title    text, required
      year     whole number from 2000 to 2100, required
      summary  text, at most 280 characters, required
      tags     list of text, defaults to an empty list
      url      a web address (HttpUrl) or None, defaults to None   (the live app)
      repo     a web address (HttpUrl) or None, defaults to None   (the code)
    """


class Site(BaseModel):
    model_config = ConfigDict(extra="forbid")

    profile: Profile
    projects: list[Project]


def load_site(path: Path) -> Site:
    """Read the YAML file and validate it. Invalid content raises pydantic.ValidationError."""
    # TODO: yaml.safe_load the file, then Site.model_validate(...)
    raise NotImplementedError


def render(site: Site, template_dir: Path = ROOT / "templates") -> str:
    """Return the page HTML. Projects newest first. All text HTML-escaped (autoescape)."""
    # TODO: an Environment with a FileSystemLoader and select_autoescape(), get "index.html.j2",
    #       render with profile=..., projects=<sorted newest first>, year=<the newest project's year>
    raise NotImplementedError


def build(
    source: Path, out_dir: Path, template_dir: Path = ROOT / "templates", static_dir: Path = ROOT / "static"
) -> Path:
    """Validate, render, write out_dir/index.html, copy every file in static_dir. Return the index path."""
    # TODO
    raise NotImplementedError


if __name__ == "__main__":
    out = build(ROOT / "projects.yaml", Path(sys.argv[1] if len(sys.argv) > 1 else "_site"))
    print(f"wrote {out}")
