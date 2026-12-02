"""Helpers for the opt-in problem tests: look for the brief's numbers in a printed report."""

from __future__ import annotations


def line_with(report: str, *tokens: str) -> bool:
    """True when one printed line holds every token (plain text, no formatting rules)."""
    return any(all(token in line for token in tokens) for line in report.splitlines())
