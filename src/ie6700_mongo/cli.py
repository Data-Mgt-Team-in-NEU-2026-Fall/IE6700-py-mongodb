"""Command-line interface: ``ie6700-mongo load | status | check``.

Exit status: 0 success, 1 a database, connection, load or verification failure,
2 a usage or configuration problem. Progress and diagnostics go to standard
error, so ``--format json`` and ``--format csv`` write only data to standard output.
"""

from __future__ import annotations

import argparse
import sys
from collections.abc import Sequence
from pathlib import Path
from typing import TextIO

from pymongo import MongoClient
from pymongo.errors import PyMongoError

from . import __version__, db
from .checks import CheckResult, failing, run_checks
from .config import ConfigError, Settings, load_settings
from .loader import NotEmptyDatabaseError, load
from .paths import SeedFilesError, seed_dir
from .render import FORMATS, ResultSet, configure_stdio, render_results, write_text

EXIT_OK = 0
EXIT_FAILURE = 1
EXIT_USAGE = 2


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="ie6700-mongo",
        description="Load, check and practise on the IE6700 course MongoDB database.",
    )
    parser.add_argument("--version", action="version", version=f"ie6700-mongo {__version__}")
    commands = parser.add_subparsers(dest="command", metavar="COMMAND", required=True)

    commands.add_parser(
        "load",
        help="create the 14 collections and insert the seed data into an empty database",
    )
    status = commands.add_parser("status", help="show the server version and the document count per collection")
    _add_format(status)
    check = commands.add_parser("check", help="run the 14 data-health checks (read-only)")
    _add_format(check)
    return parser


def _add_format(parser: argparse.ArgumentParser) -> None:
    parser.add_argument(
        "--format",
        choices=FORMATS,
        default="table",
        help="output format (default: table)",
    )


def main(
    argv: Sequence[str] | None = None,
    *,
    environ: dict[str, str] | None = None,
    cwd: Path | None = None,
    repo_root: Path | None = None,
) -> int:
    """Run the CLI and return the exit status."""
    configure_stdio()
    try:
        args = build_parser().parse_args(argv)
    except SystemExit as exc:  # --help, --version and usage errors; argparse has printed the text
        return int(exc.code or 0)

    out, err = sys.stdout, sys.stderr
    try:
        settings = load_settings(environ=environ, cwd=cwd, repo_root=repo_root)
    except ConfigError as exc:
        _error(err, None, f"configuration error: {exc}", usage=True)
        return EXIT_USAGE

    client: MongoClient | None = None
    try:
        client = db.connect(settings)
        return _dispatch(args.command, args, settings, client, out, err)
    except db.UnsupportedServerError as exc:
        _error(err, settings, str(exc))
    except NotEmptyDatabaseError as exc:
        _error(err, settings, str(exc))
    except SeedFilesError as exc:
        _error(err, settings, str(exc))
    except PyMongoError as exc:
        _error(err, settings, f"MongoDB error at {settings.safe_uri}: {_driver_message(exc)}")
    finally:
        if client is not None:
            client.close()
    return EXIT_FAILURE


def _dispatch(
    command: str,
    args: argparse.Namespace,
    settings: Settings,
    client: MongoClient,
    out: TextIO,
    err: TextIO,
) -> int:
    version = db.server_version(client)
    db.check_server_version(version)
    if command == "load":
        return cmd_load(settings, client, version, err)
    if command == "status":
        return cmd_status(settings, client, version, args.format, out, err)
    if command == "check":
        return cmd_check(settings, client, version, args.format, out, err)
    raise AssertionError(f"unhandled command: {command}")


def cmd_load(settings: Settings, client: MongoClient, version: str, err: TextIO) -> int:
    _log(err, f"Connected to {settings.safe_uri} (MongoDB {version}).")
    folder = seed_dir()
    database = db.course_database(client, settings)
    inserted = load(database, folder, progress=lambda message: _log(err, message))
    total = sum(inserted.values())
    _log(err, f"Loaded {total} documents into {len(inserted)} collections of {settings.database}.")
    return EXIT_OK


def cmd_status(
    settings: Settings,
    client: MongoClient,
    version: str,
    fmt: str,
    out: TextIO,
    err: TextIO,
) -> int:
    database = db.course_database(client, settings)
    counts = db.collection_counts(database)
    server = ResultSet(
        heading="Server",
        columns=("mongodb_version", "host", "port", "database"),
        rows=((version, settings.host, settings.port, settings.database),),
    )
    collections = ResultSet(
        heading=f"Collections in {settings.database}",
        columns=("collection", "documents"),
        rows=tuple((name, count) for name, count in counts),
    )
    render_results([server, collections], fmt, out)
    if db.is_empty(counts):
        _error(
            err,
            settings,
            f"The database {settings.database} is empty. Run ie6700-mongo load first "
            "(or mongo/reset.sh --load for the Docker sandbox).",
        )
        return EXIT_FAILURE
    _log(err, f"{len(counts)} collection(s) in {settings.database}.")
    return EXIT_OK


def cmd_check(
    settings: Settings,
    client: MongoClient,
    version: str,
    fmt: str,
    out: TextIO,
    err: TextIO,
) -> int:
    database = db.course_database(client, settings)
    counts = db.collection_counts(database)
    if db.is_empty(counts):
        _error(err, settings, f"The database {settings.database} is empty. Run ie6700-mongo load first.")
        return EXIT_FAILURE

    results: list[CheckResult] = run_checks(database)
    table = ResultSet(
        heading="Data-health checks",
        columns=("check", "violations", "result"),
        rows=tuple((r.name, r.violations, "PASS" if r.passed else "FAIL") for r in results),
    )
    render_results([table], fmt, out)
    bad = failing(results)
    summary = f"Data-health checks: {len(results) - len(bad)} passed, {len(bad)} failed of {len(results)}."
    _log(out if fmt == "table" else err, summary)
    if not bad:
        return EXIT_OK
    for result in bad:
        _log(err, f"FAIL: {result.name} ({result.violations} document(s))")
    return EXIT_FAILURE


def _log(stream: TextIO, message: str) -> None:
    _flush_stdout(stream)
    write_text(stream, message + "\n")


def _error(stream: TextIO, settings: Settings | None, message: str, *, usage: bool = False) -> None:
    """Write an error with the password replaced by ``***`` everywhere it appears."""
    text = settings.redact(message) if settings is not None else message
    _flush_stdout(stream)
    prefix = "ie6700-mongo: " if usage else "ie6700-mongo: error: "
    write_text(stream, f"{prefix}{text}\n")


def _flush_stdout(stream: TextIO) -> None:
    """Keep standard output and standard error in order when both go to one terminal."""
    if stream is not sys.stdout:
        sys.stdout.flush()


def _driver_message(exc: PyMongoError) -> str:
    return str(exc).splitlines()[0] if str(exc) else exc.__class__.__name__


if __name__ == "__main__":  # pragma: no cover
    sys.exit(main())
