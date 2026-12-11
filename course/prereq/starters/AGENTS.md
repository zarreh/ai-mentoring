# AGENTS.md (example for your site repo)

Instructions for AI coding assistants working in this repository. Claude Code, Codex and Copilot read
this file (Claude Code: add `@AGENTS.md` to a CLAUDE.md, or copy it there).

## Project
Personal portfolio. `build.py` renders `projects.yaml` with `templates/index.html.j2` into a static page.

## Commands
- `make check` must pass before you say you are done.
- `make serve` to preview.

## Rules
- Plain HTML and CSS. No JavaScript frameworks, no new CDN links, no tracking scripts.
- Do not add dependencies without asking.
- New behaviour in `build.py` needs a test in `tests/test_build.py`. Do not edit existing tests to make them pass.
- Never add personal contact details beyond what is already in `projects.yaml`.
- Keep changes small: one feature per branch.
