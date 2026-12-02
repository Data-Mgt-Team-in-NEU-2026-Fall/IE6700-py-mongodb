"""Opt-in problem tests. They run only with ``python -m pytest -m problems``.

Each test runs a problem module's main() and looks for the expected numbers of its
brief in the printed report. Before a problem is solved the module exits with
status 3, so every test in its file fails; that is the members' progress signal.
"""

from __future__ import annotations

import importlib

import pytest


@pytest.fixture
def run_problem(capsys):
    def run(module_name: str, argv: list[str]) -> tuple[int, str]:
        module = importlib.import_module(f"ie6700_mongo.analytics.{module_name}")
        code = module.main(argv)
        return code, capsys.readouterr().out

    return run
