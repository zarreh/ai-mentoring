# Site build starter (Tier 0, T5)

Turns your hand-written page into a generated one: content in `projects.yaml`, layout in `templates/index.html.j2`, and a tested `build.py` in between.

Copy into your `<username>.github.io` repo, on a branch, following guide T5:

```
build.py              you finish the TODOs
projects.yaml         your content
templates/index.html.j2   your T2 index.html, with {{ ... }} placeholders
static/style.css      your T2 style.css
tests/test_build.py   the specification; do not edit
pyproject.toml Makefile
```

```bash
make install     # first time
make test        # red until build.py is done
make check       # lint + tests
make serve       # build into docs/ and preview at http://localhost:8000
```
