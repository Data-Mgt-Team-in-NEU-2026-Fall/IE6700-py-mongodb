"""Create the 5 collections and insert the seed documents.

``load`` refuses to run when any course collection already holds documents, so
a second run changes nothing. The sandbox is reset with ``mongo/reset.sh --load``.
"""

import json
from pathlib import Path

from bson import json_util

from .model import COLLECTIONS
from .paths import seed_file_name

RESET_HINT = (
    "Reset the sandbox first with mongo/reset.sh --load (or drop the course database), "
    "then run ie6700-mongo load again."
)


class NotEmptyDatabaseError(Exception):
    """The course database already holds documents, so nothing is loaded."""


def read_seed_file(folder, collection):
    """Read one collection's seed file. Extended JSON ($date, $numberDecimal) is decoded."""
    text = (Path(folder) / seed_file_name(collection)).read_text(encoding="utf-8")
    documents = json_util.loads(text)
    if not isinstance(documents, list):
        raise ValueError(f"{seed_file_name(collection)} must hold a JSON array")
    return documents


def existing_documents(database):
    """Document count of each course collection that already holds documents."""
    found = {}
    for name in COLLECTIONS:
        count = database[name].count_documents({})
        if count:
            found[name] = int(count)
    return found


def load(database, folder, progress=None):
    """Insert the seed. Returns the inserted count per collection.

    Raises NotEmptyDatabaseError before changing anything when the database already holds documents.
    """
    say = progress or (lambda _message: None)
    found = existing_documents(database)
    if found:
        listing = ", ".join(f"{name} {count}" for name, count in found.items())
        raise NotEmptyDatabaseError(
            f"The course database {database.name} already holds documents ({listing}). {RESET_HINT}"
        )

    inserted = {}
    for name in COLLECTIONS:
        documents = read_seed_file(folder, name)
        database[name].insert_many(documents)  # MongoDB creates the collection on the first insert
        inserted[name] = len(documents)
        say(f"{name}: {len(documents)} documents")
    return inserted
