"""Seed folder discovery: checkout, working directory and the IE6700_SEED_DIR override."""

from __future__ import annotations

import pytest

from ie6700_mongo.model import COLLECTIONS
from ie6700_mongo.paths import SEED_DIR_ENV, SeedFilesError, REPO_ROOT, seed_dir


def _write_seed(folder):
    folder.mkdir(parents=True, exist_ok=True)
    for name in COLLECTIONS:
        (folder / f"{name}.json").write_text("[]\n", encoding="utf-8")
    return folder


def test_override_names_a_complete_seed_folder(tmp_path):
    folder = _write_seed(tmp_path / "elsewhere")
    assert seed_dir(environ={SEED_DIR_ENV: str(folder)}, cwd=tmp_path, repo_root=tmp_path) == folder


def test_override_without_all_files_is_an_error(tmp_path):
    folder = _write_seed(tmp_path / "partial")
    (folder / "items.json").unlink()
    with pytest.raises(SeedFilesError) as info:
        seed_dir(environ={SEED_DIR_ENV: str(folder)}, cwd=tmp_path, repo_root=tmp_path)
    assert SEED_DIR_ENV in str(info.value)


def test_working_directory_checkout_is_found(tmp_path):
    folder = _write_seed(tmp_path / "mongo" / "seed")
    assert seed_dir(environ={}, cwd=tmp_path, repo_root=tmp_path / "nowhere") == folder


def test_missing_seed_folder_names_the_override(tmp_path):
    with pytest.raises(SeedFilesError) as info:
        seed_dir(environ={}, cwd=tmp_path, repo_root=tmp_path)
    assert SEED_DIR_ENV in str(info.value)


def test_this_checkout_has_its_seed_folder():
    assert seed_dir(environ={}, cwd=REPO_ROOT, repo_root=REPO_ROOT) == REPO_ROOT / "mongo" / "seed"
