"""Build the portfolio page: projects.yaml + templates/index.html.j2 -> <out_dir>/index.html.

Usage:  uv run python build.py docs      (or: make build)

REFERENCE SOLUTION (mentor only). Not for students.
"""

import shutil
import sys
from pathlib import Path

import yaml
from jinja2 import Environment, FileSystemLoader, select_autoescape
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
    """One project card."""

    model_config = ConfigDict(extra="forbid")

    title: str
    year: int = Field(ge=2000, le=2100)
    summary: str = Field(max_length=280)
    tags: list[str] = []
    url: HttpUrl | None = None
    repo: HttpUrl | None = None


class Site(BaseModel):
    model_config = ConfigDict(extra="forbid")

    profile: Profile
    projects: list[Project]


def load_site(path: Path) -> Site:
    """Read the YAML file and validate it. Invalid content raises pydantic.ValidationError."""
    return Site.model_validate(yaml.safe_load(path.read_text(encoding="utf-8")))


def render(site: Site, template_dir: Path = ROOT / "templates") -> str:
    """Return the page HTML. Projects newest first. All text HTML-escaped (autoescape)."""
    env = Environment(loader=FileSystemLoader(template_dir), autoescape=select_autoescape(["html", "j2"]))
    projects = sorted(site.projects, key=lambda p: p.year, reverse=True)
    year = projects[0].year if projects else ""
    return env.get_template("index.html.j2").render(profile=site.profile, projects=projects, year=year)


def build(
    source: Path, out_dir: Path, template_dir: Path = ROOT / "templates", static_dir: Path = ROOT / "static"
) -> Path:
    """Validate, render, write out_dir/index.html, copy every file in static_dir. Return the index path."""
    html = render(load_site(source), template_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    index = out_dir / "index.html"
    index.write_text(html, encoding="utf-8")
    shutil.copytree(static_dir, out_dir, dirs_exist_ok=True)
    return index


if __name__ == "__main__":
    out = build(ROOT / "projects.yaml", Path(sys.argv[1] if len(sys.argv) > 1 else "_site"))
    print(f"wrote {out}")
