#!/usr/bin/env bash
# Deploy one tagged version. Run on the server:   ./deploy/deploy.sh v1.0.0
set -euo pipefail
cd "$(dirname "$0")"

version=${1:?usage: deploy.sh <git tag>}
for file in .env caddy.env; do
  [ -f "$file" ] || { echo "Missing deploy/$file (copy $file.example and fill it in)"; exit 1; }
done

git fetch --tags --quiet
git rev-parse --quiet --verify "refs/tags/$version" >/dev/null || { echo "There is no tag $version"; exit 1; }
current=$(cat .current 2>/dev/null || true)

compose() { docker compose -f compose.prod.yaml "$@"; }

# Build exactly what was tagged, without touching the files you have checked out.
# A version already built is reused, so a rollback takes seconds.
if ! docker image inspect "app:$version" >/dev/null 2>&1; then
  git -C "$(git rev-parse --show-toplevel)" archive --format=tar "$version" | docker build -t "app:$version" -
fi

# --wait: succeed only when every health check passes
if ! VERSION=$version compose up -d --wait --wait-timeout 120; then
  echo "Deploy of $version FAILED. Last log lines:"
  VERSION=$version compose logs --tail 30 api ui
  if [ -n "$current" ]; then
    echo "Putting $current back..."
    VERSION=$current compose up -d --wait --wait-timeout 120
  fi
  exit 1
fi

if [ "$version" != "$current" ]; then
  echo "$current" > .previous
  echo "$version" > .current
fi
echo "Deployed $version"
