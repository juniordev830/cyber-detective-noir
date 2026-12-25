"""Read-only investigation progress report. Does not reveal hidden solutions."""
import argparse
import json
import sys
from pathlib import Path

from investigation import Investigation, demo_case
from save_io import read_json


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


def load_case(path: Path) -> Investigation:
    return Investigation.from_dict(read_json(path))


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
