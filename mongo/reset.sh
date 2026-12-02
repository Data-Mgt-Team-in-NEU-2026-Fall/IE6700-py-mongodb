#!/usr/bin/env bash
set -Eeuo pipefail

usage() {
  printf 'Usage: %s [--load] [--help]\n' "$0"
  printf 'Recreate the neu-ie6700-mongo sandbox (MongoDB 8.0) with an empty data volume.\n'
  printf 'All course data in this sandbox is deleted.\n'
  printf '  --load  also load the course seed (same as mongo/db.sh load).\n'
  printf 'Without --load the sandbox is empty; the seed is never loaded implicitly.\n'
}

load=0
if [[ $# -gt 1 ]]; then
  usage >&2
  exit 2
fi
if [[ $# -eq 1 ]]; then
  case "$1" in
    --help) usage; exit 0 ;;
    --load) load=1 ;;
    *) usage >&2; exit 2 ;;
  esac
fi

script_dir="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
project_dir="$(cd -- "$script_dir/.." && pwd)"
compose=(docker compose
  --project-name neu-ie6700-mongo
  --project-directory "$project_dir"
  --file "$project_dir/docker-compose.yaml")

docker info >/dev/null
"${compose[@]}" config --quiet
"${compose[@]}" pull --policy missing mongo

on_error() {
  local status=$?
  printf 'Reset failed. Recent MongoDB logs follow:\n' >&2
  "${compose[@]}" logs --no-color --tail 60 mongo >&2 || true
  exit "$status"
}
trap on_error ERR

printf 'Resetting the neu-ie6700-mongo sandbox and its data volume...\n'
"${compose[@]}" down --volumes
"${compose[@]}" up --detach --wait --wait-timeout 180 mongo
if [[ $load -eq 1 ]]; then
  "$script_dir/db.sh" load
  printf 'MongoDB is ready with the course data loaded.\n'
else
  printf 'MongoDB is ready. The sandbox is empty; run mongo/db.sh load to import the data.\n'
fi
