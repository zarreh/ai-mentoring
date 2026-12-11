"""Tests for build.py. Read them: they are the specification."""

from pathlib import Path

import pytest
import yaml
from pydantic import ValidationError

from build import build, load_site, render

SAMPLE = Path(__file__).parents[1] / "projects.yaml"


def write_yaml(tmp_path: Path, data: dict) -> Path:
    path = tmp_path / "projects.yaml"
    path.write_text(yaml.safe_dump(data))
    return path


def sample_data() -> dict:
    return yaml.safe_load(SAMPLE.read_text())


def test_sample_file_is_valid():
    site = load_site(SAMPLE)
    assert site.profile.name
    assert len(site.projects) >= 1


@pytest.mark.parametrize(
    "field, bad_value",
    [("summary", "x" * 281), ("year", 1999), ("url", "not a url"), ("titel", "typo in a key")],
)
def test_invalid_project_is_rejected(tmp_path, field, bad_value):
    data = sample_data()
    data["projects"][0][field] = bad_value
    with pytest.raises(ValidationError):
        load_site(write_yaml(tmp_path, data))


def test_tags_and_links_are_optional(tmp_path):
    data = sample_data()
    data["projects"] = [{"title": "Minimal", "year": 2026, "summary": "Only the required fields."}]
    project = load_site(write_yaml(tmp_path, data)).projects[0]
    assert project.tags == [] and project.url is None and project.repo is None


def test_render_shows_every_project_newest_first(tmp_path):
    data = sample_data()
    data["projects"] = [
        {"title": "Older project", "year": 2024, "summary": "a"},
        {"title": "Newer project", "year": 2026, "summary": "b"},
    ]
    html = render(load_site(write_yaml(tmp_path, data)))
    assert data["profile"]["name"] in html
    assert html.index("Newer project") < html.index("Older project")


def test_render_escapes_html(tmp_path):
    data = sample_data()
    data["projects"][0]["title"] = "<script>alert('hi')</script>"
    html = render(load_site(write_yaml(tmp_path, data)))
    assert "<script>" not in html
    assert "&lt;script&gt;" in html


def test_build_writes_page_and_static_files(tmp_path):
    index = build(SAMPLE, tmp_path / "out")
    assert index == tmp_path / "out" / "index.html"
    assert "<!DOCTYPE html>" in index.read_text()
    assert (tmp_path / "out" / "style.css").exists()
