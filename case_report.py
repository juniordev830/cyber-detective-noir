"""Read-only investigation progress report. Does not reveal hidden solutions."""
import argparse
import json
import os
import stat
import sys
from pathlib import Path

from investigation import Investigation, demo_case


def summary(case: Investigation) -> dict:
    """Produce deterministic, JSON-safe guidance without mutating clues."""
    discovered, total = case.progress()
    pending = sorted(identifier for identifier in case.clues if identifier not in case.discovered)
    reachable = sorted(clue.identifier for clue in case.clues.values()
                       if clue.identifier in pending
                       and set(clue.unlocks).issubset(case.discovered))
    blocked = {identifier: list(unmet) for identifier, unmet in sorted(case.blocked().items())}
    return {
        "collected": discovered,
        "total": total,
        "remaining": len(pending),
        "available_clues": reachable,
        "blocked_prerequisites": blocked,
        "solved_all": discovered == total,
    }


def _unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("duplicate JSON field")
        result[key] = value
    return result


def load_case(path: Path) -> Investigation:
    limit = 1_048_576
    # Check the opened file and bound the actual bytes read, not just its
    # earlier metadata. Only regular save files are supported.
    try:
        descriptor = os.open(path, os.O_RDONLY | getattr(os, "O_NONBLOCK", 0))
    except FileNotFoundError:
        raise ValueError("save missing") from None
    try:
        if not stat.S_ISREG(os.fstat(descriptor).st_mode):
            raise ValueError("save must be a regular file")
        with os.fdopen(descriptor, "rb", closefd=False) as source:
            raw = source.read(limit + 1)
    finally:
        os.close(descriptor)
    if len(raw) > limit:
        raise ValueError("save exceeds 1 MiB")
    data = json.loads(raw.decode("utf-8"), object_pairs_hook=_unique_object)
    return Investigation.from_dict(data)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Read-only investigation progress")
    parser.add_argument("save", nargs="?", type=Path)
    parser.add_argument("--counts", action="store_true", help="omit clue identifiers and prerequisites")
    args = parser.parse_args()
    try:
        case = load_case(args.save) if args.save is not None else demo_case()
        report = summary(case)
        if args.counts:
            report["available"] = len(report.pop("available_clues"))
            report["blocked"] = len(report.pop("blocked_prerequisites"))
        print(json.dumps(report, ensure_ascii=False, indent=2))
    except (ValueError, OSError, RecursionError):
        print("Erro: arquivo de investigação ausente ou inválido", file=sys.stderr)
        raise SystemExit(2) from None
