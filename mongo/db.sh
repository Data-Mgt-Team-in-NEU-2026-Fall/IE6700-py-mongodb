#!/usr/bin/env bash
set -Eeuo pipefail

usage() {
  cat <<'USAGE'
Usage: mongo/db.sh <command>

  load      Load the seed into an empty course database (runs ie6700-mongo load in the app container).
  status    Show the server version and the document count of each collection.
  check     Run the 14 data-health checks (read-only; exit 1 when a check fails).
  shell     Open mongosh on the seattle_marketplace database.

Start or recreate the server with mongo/reset.sh (add --load to load the data as well).
USAGE
}

script_dir="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
project_dir="$(cd -- "$script_dir/.." && pwd)"
compose=(docker compose
  --project-name neu-ie6700-mongo
  --project-directory "$project_dir"
  --file "$project_dir/docker-compose.yaml")

require_running() {
  if [[ -z "$("${compose[@]}" ps --status running --quiet mongo)" ]]; then
    printf 'The MongoDB container is not running. Start it with mongo/reset.sh (or docker compose up -d --wait)\n' >&2
    exit 1
  fi
}

# Run one ie6700-mongo command in the app container, which shares the sandbox network.
run_tool() {
  "${compose[@]}" --profile app run --rm --no-deps -T app ie6700-mongo "$@"
}

command="${1:-}"
shift || true
case "$command" in
  load|shell)
    if [[ $# -gt 0 ]]; then
      usage >&2
      exit 2
    fi
    ;;
  status|check)
    ;;
  -h|--help|help)
    usage
    exit 0
    ;;
  *)
    usage >&2
    exit 2
    ;;
esac

case "$command" in
  load)
    require_running
    run_tool load
    ;;
  status|check)
    # Extra arguments (such as --format json) go to ie6700-mongo unchanged.
    require_running
    run_tool "$command" "$@"
    ;;
  shell)
    require_running
    exec "${compose[@]}" exec mongo sh -c \
      'exec mongosh --quiet -u "$MONGO_INITDB_ROOT_USERNAME" -p "$MONGO_INITDB_ROOT_PASSWORD" --authenticationDatabase admin seattle_marketplace'
    ;;
esac
