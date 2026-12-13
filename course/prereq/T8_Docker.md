# T8 · Docker

**Async, about 60 minutes** · Checked at **Session 8** · **Milestone: Fridge Chef runs in a container**

## Goal

Package an application with everything it needs into an **image**, run it as a **container** anywhere, and run several services together with **Compose**.

## Setup

- **Windows:** install **Docker Desktop**, then **Settings > Resources > WSL integration**: enable it for Ubuntu. Use `docker` from the Ubuntu terminal.
- **macOS:** Docker Desktop.
- **Linux:** Docker Engine from docs.docker.com/engine/install.
- Check: `docker run --rm hello-world`.

## 1. The ideas

| Term | Meaning |
|---|---|
| **Image** | A read-only package: an OS base, Python, your dependencies and code. Built from a `Dockerfile` |
| **Container** | A running instance of an image. Isolated, disposable; start ten from one image |
| **Layer** | Each `Dockerfile` instruction adds one; unchanged layers are reused from cache |
| **Registry** | Where images are shared: Docker Hub, GitHub Container Registry (`ghcr.io`) |
| **Port mapping** | `-p 8080:80`: your machine's port 8080 to the container's port 80 |
| **Volume** | Storage that outlives a container (databases, uploaded files) |

Why teams use it: "works on my machine" becomes "works in this image", and the same image runs on a laptop, in CI and on any server or cloud.

```bash
docker run --rm -p 8080:80 nginx:1.30-alpine     # a web server in one line: open http://localhost:8080
docker ps                                       # running containers
docker images                                   # images on your machine
docker logs <container>                          # its output
docker exec -it <container> sh                  # a shell inside it
docker stop <container>
```

## 2. Multi-stage builds, with your site (optional)

Copy `starters/site_docker/Dockerfile` and `.dockerignore` into your site repo and read them:

- **Stage 1** (`python:3.12-slim`) installs from `uv.lock` and runs `build.py`.
- **Stage 2** (`nginx`) copies **only** the built HTML and CSS. The final image has no Python, no uv, no source: small and little to attack.
- `.dockerignore` keeps `.git`, `.venv`, `.env` and tests out of the build entirely.

```bash
docker build -t portfolio .
docker run --rm -p 8080:80 portfolio          # http://localhost:8080
docker images portfolio                       # note the size
```

Add `docker-build` and `docker-run` targets to your `Makefile` (copy the pattern from the reference repo).

## 3. Fridge Chef (required)

Read the reference `Dockerfile`:

1. Base image `python:3.12-slim`; `uv` copied from its official image at a pinned version.
2. **Dependencies first** (`COPY pyproject.toml uv.lock`, `uv sync --locked --no-dev --no-install-project`), **code second**. Editing code then rebuilds only the last layers: seconds instead of minutes.
3. `--no-dev`: pytest, ruff and pre-commit are not in the production image.
4. A non-root user (`USER app`).
5. **No secrets in the image.** Anyone with the image can read every file in it. The key arrives at run time.

```bash
make docker-build
docker run --rm -p 8000:8000 --env-file .env incident-extractor     # the API: http://localhost:8000/docs
```

**Compose** runs several containers as one app. The reference `compose.yaml` starts the API and the UI from the same image with different commands, both reading `.env`:

```bash
make docker-up        # docker compose up --build
make docker-down
```

Do the same for Fridge Chef: `Dockerfile`, `.dockerignore`, `compose.yaml`, `make docker-build` and `make docker-up` (UI only, so one service). This is the practice run for deploying Project 3. Optional: a CI step that runs `docker build .` so a broken Dockerfile fails the PR.

## Security note

`docker history <image>` shows every layer's command, and anything ever copied in can be recovered, even if a later layer deletes it. So `.env` belongs in `.dockerignore`, keys arrive with `--env-file` or the platform's secrets, and images run as a non-root user. Pull base images only from official sources and pin their versions.

## Done when

- [ ] Fridge Chef runs with `make docker-up`, UI on 8501.
- [ ] `docker history` of its image shows no secret.
- [ ] Optional: `docker run -p 8080:80 portfolio` serves your site.

## Be ready to answer

1. Image vs container: explain it with Fridge Chef.
2. Why copy `pyproject.toml` and `uv.lock` before the source code?
3. Why is the site's final image so much smaller than the builder stage?
4. How does the container get your API key, and why not with `COPY .env`?
