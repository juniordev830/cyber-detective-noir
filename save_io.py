"""Bounded local JSON reads and cooperative CLI save transactions."""
from contextlib import contextmanager
import json
import os
from pathlib import Path
import stat

SAVE_LIMIT = 1_048_576


def _unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("duplicate JSON field")
        result[key] = value
    return result


def _reject_constant(value):
    raise ValueError("nonstandard JSON constant")


def read_json(path: Path):
    """Read a regular file without waiting for a FIFO writer on POSIX."""
    try:
        descriptor = os.open(path, os.O_RDONLY | getattr(os, "O_NONBLOCK", 0)
                             | getattr(os, "O_BINARY", 0))
    except FileNotFoundError:
        raise ValueError("save missing") from None
    try:
        if not stat.S_ISREG(os.fstat(descriptor).st_mode):
            raise ValueError("save must be a regular file")
        with os.fdopen(descriptor, "rb", closefd=False) as source:
            raw = source.read(SAVE_LIMIT + 1)
    finally:
        os.close(descriptor)
    if len(raw) > SAVE_LIMIT:
        raise ValueError("save exceeds 1 MiB")
    try:
        return json.loads(raw.decode("utf-8"), object_pairs_hook=_unique_object,
                          parse_constant=_reject_constant)
    except (ValueError, RecursionError):
        raise ValueError("invalid case save JSON") from None


@contextmanager
def save_transaction(target: Path):
    """Serialize cooperating CLI writers; never remove another writer's lock."""
    path = target.parent.resolve() / target.name
    lock = path.with_name(path.name + ".lock")
    try:
        descriptor = os.open(lock, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    except FileExistsError:
        raise ValueError("save busy; retry after the other command finishes") from None
    try:
        os.close(descriptor)
        if path.is_symlink():
            raise ValueError("symbolic link saves are read-only")
        yield path
    finally:
        lock.unlink()
