"""Atomically save the current inference report, including incomplete runs."""
import json
from pathlib import Path
from tempfile import NamedTemporaryFile


def save_report(path, report):
    path.parent.mkdir(parents=True, exist_ok=True)
    with NamedTemporaryFile(dir=path.parent, delete=False) as staged:
        temporary = Path(staged.name)
        try:
            staged.write((json.dumps(report, ensure_ascii=False, indent=2) + "\n").encode("utf-8"))
        except OSError:
            staged.close()
            temporary.unlink(missing_ok=True)
            raise
    try:
        temporary.replace(path)
    finally:
        temporary.unlink(missing_ok=True)
