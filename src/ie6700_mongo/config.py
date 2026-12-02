"""Read the MongoDB connection from the environment or a .env file.

``MONGODB_URI`` has the form ``mongodb://user:password@host:port/?authSource=admin``.
``MONGODB_DATABASE`` names the course database and defaults to ``seattle_marketplace``.
A variable set in the environment wins over the same variable in the file. The
file is ``.env`` in the working directory, or in the repository root when the
working directory has none. The password never appears in a message: it is
shown as ``***``.
"""

from __future__ import annotations

import os
import re
from collections.abc import Mapping
from dataclasses import dataclass, field
from pathlib import Path
from urllib.parse import unquote, urlsplit

from dotenv import dotenv_values

from .model import DEFAULT_DATABASE
from .paths import REPO_ROOT

URI_VAR = "MONGODB_URI"
DATABASE_VAR = "MONGODB_DATABASE"
ENV_FILE_NAME = ".env"
EXAMPLE_FILE_NAME = ".env.example"
DEFAULT_PORT = 27017
SCHEME = "mongodb"

_INVALID_DATABASE_CHARS = re.compile(r"[/\\.\"$*<>:|?\s]")


class ConfigError(Exception):
    """The connection settings are missing or unusable. The message never contains the password."""


@dataclass(frozen=True)
class Settings:
    host: str
    port: int
    username: str
    password: str = field(repr=False)
    database: str
    uri: str = field(repr=False)
    source: str

    @property
    def safe_uri(self) -> str:
        """The connection target with the password replaced by ``***``."""
        host = f"[{self.host}]" if ":" in self.host else self.host
        auth = ""
        if self.username:
            auth = f"{self.username}:***@" if self.password else f"{self.username}@"
        return f"{SCHEME}://{auth}{host}:{self.port}/{self.database}"

    def redact(self, text: str) -> str:
        """Replace the password wherever it appears in ``text``."""
        if self.password:
            return text.replace(self.password, "***")
        return text


def find_env_file(cwd: Path, repo_root: Path) -> Path | None:
    """Return the ``.env`` to read: the working directory first, then the repository root."""
    for folder in (cwd, repo_root):
        candidate = folder / ENV_FILE_NAME
        if candidate.is_file():
            return candidate
    return None


def parse_mongodb_uri(raw: str, database: str, source: str = URI_VAR) -> Settings:
    """Parse a ``mongodb://`` URI. Raises :class:`ConfigError` without echoing the URI."""
    try:
        parts = urlsplit(raw.strip())
        host = parts.hostname
        port = parts.port
    except ValueError:
        raise ConfigError(_malformed("it cannot be parsed")) from None

    if parts.scheme.lower() != SCHEME:
        raise ConfigError(
            f"{URI_VAR} must start with {SCHEME}://. Only {SCHEME}:// is supported. "
            f"See {EXAMPLE_FILE_NAME} for the format."
        )
    if not host:
        raise ConfigError(_malformed("no host is given"))
    if not _valid_database(database):
        raise ConfigError(
            f"{DATABASE_VAR} is not a valid database name: {database!r}. "
            "Use letters, digits and underscores only."
        )

    return Settings(
        host=host,
        port=port if port is not None else DEFAULT_PORT,
        username=unquote(parts.username or ""),
        password=unquote(parts.password) if parts.password is not None else "",
        database=database,
        uri=raw.strip(),
        source=source,
    )


def load_settings(
    environ: Mapping[str, str] | None = None,
    cwd: Path | None = None,
    repo_root: Path | None = None,
) -> Settings:
    """Return the settings from the environment, falling back to the first ``.env`` found."""
    env = os.environ if environ is None else environ
    env_file = find_env_file(
        Path.cwd() if cwd is None else Path(cwd),
        REPO_ROOT if repo_root is None else Path(repo_root),
    )
    file_values: Mapping[str, str | None] = dotenv_values(env_file) if env_file else {}

    raw = (env.get(URI_VAR) or "").strip()
    source = "environment"
    if not raw:
        raw = (file_values.get(URI_VAR) or "").strip()
        source = str(env_file) if env_file is not None else source
    if not raw:
        where = f" in {env_file}" if env_file is not None else ""
        raise ConfigError(
            f"{URI_VAR} is missing{where}. Copy {EXAMPLE_FILE_NAME} to {ENV_FILE_NAME} "
            f"and set it, or set the {URI_VAR} environment variable."
        )

    database = (env.get(DATABASE_VAR) or "").strip()
    if not database:
        database = (file_values.get(DATABASE_VAR) or "").strip()
    database = database or DEFAULT_DATABASE
    return parse_mongodb_uri(raw, database, source)


def _valid_database(name: str) -> bool:
    return bool(name) and len(name) <= 63 and not _INVALID_DATABASE_CHARS.search(name)


def _malformed(reason: str) -> str:
    return (
        f"{URI_VAR} is malformed: {reason}. Expected mongodb://user:password@host:port/"
        f"?authSource=admin (see {EXAMPLE_FILE_NAME})."
    )
