"""Create a versioned, reproducible source ZIP; no external dependencies."""
import argparse
import io
from pathlib import Path
import zipfile

ROOT = Path(__file__).resolve().parents[1]
VERSION = "0.1.0"
FILES = (
    "LICENSE", "README.md", "casebook.py", "case_report.py",
    ".github/workflows/ci.yml", ".github/workflows/python-investigation.yml",
    "detective_cli.py", "investigation.py", "save_io.py",
    "docs/ENGENHARIA_REVERSA.md", "project.godot", "scenes/main.tscn",
    "scripts/case_rules.gd", "scripts/detective.gd", "tests/test_case_rules.gd",
    "tests/test_scene_flow.gd",
    "test_casebook.py", "test_case_report.py", "test_detective_cli.py",
    "test_investigation.py", "test_investigation_extended.py",
    "test_save_integrity.py", "test_source_release.py",
    "tools/build_source_release.py",
)


def build(output: Path):
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w", compression=zipfile.ZIP_STORED) as archive:
        for name in sorted(FILES):
            path = ROOT / name
            if not path.is_file() or path.is_symlink():
                raise ValueError(f"missing or linked source: {name}")
            info = zipfile.ZipInfo(name, date_time=(1980, 1, 1, 0, 0, 0))
            info.create_system = 3
            info.external_attr = 0o100644 << 16
            archive.writestr(info, path.read_bytes())
    with output.open("xb") as stream:
        stream.write(buffer.getbuffer())


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    try:
        build(args.output)
    except (OSError, ValueError):
        parser.exit(2, "Could not create a new source archive.\n")
