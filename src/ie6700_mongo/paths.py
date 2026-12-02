"""Locate the seed folder that holds the 14 JSON files of the course data.

The seed is ``mongo/seed`` in a source checkout. An installed package has no
checkout around it, so the folder is found from the current working directory
first and then from the repository root, and ``IE6700_SEED_DIR`` overrides both.
The Docker app image sets ``IE6700_SEED_DIR``.
"""

from __future__ import annotations

import os
from collections.abc import Mapping
from pathlib import Path

from .model import COLLECTIONS

SEED_DIR_ENV = "IE6700_SEED_DIR"

REPO_ROOT = Path(__file__).resolve().parents[2]


class SeedFilesError(Exception):
    """The seed folder cannot be found, or it lacks one of the collection files."""


def seed_file_name(collection: str) -> str:
    return f"{collection}.json"


def is_seed_dir(path: Path) -> bool:
    return all((path / seed_file_name(name)).is_file() for name in COLLECTIONS)


def seed_dir(
    environ: Mapping[str, str] | None = None,
    cwd: Path | None = None,
    repo_root: Path | None = None,
) -> Path:
    """Return the folder that holds the seed files, or raise :class:`SeedFilesError`."""
    env = os.environ if environ is None else environ
    override = (env.get(SEED_DIR_ENV) or "").strip()
    if override:
        folder = Path(override).expanduser()
        if not is_seed_dir(folder):
            raise SeedFilesError(
                f"{SEED_DIR_ENV} is set to {folder}, which does not hold all "
                f"{len(COLLECTIONS)} seed files (<collection>.json)."
            )
        return folder

    start = Path.cwd() if cwd is None else Path(cwd)
    root = REPO_ROOT if repo_root is None else Path(repo_root)
    for base in (start, root):
        candidate = base / "mongo" / "seed"
        if is_seed_dir(candidate):
            return candidate
    raise SeedFilesError(
        "The seed folder mongo/seed was not found. Run ie6700-mongo from a checkout of this "
        f"repository, or set {SEED_DIR_ENV} to a folder that holds the {len(COLLECTIONS)} "
        "seed JSON files."
    )
