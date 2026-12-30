"""Shared by the checks. Each check is run as: python CHECK.py PROJECT ORIGINAL"""

import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

PROJECT, ORIGINAL = Path(sys.argv[1]), Path(sys.argv[2])
sys.path.insert(0, str(PROJECT))  # so a check can import the project's code
PASSED = "ALL CHECKS PASSED"


def unchanged(name):
    return (PROJECT / name).is_file() and (PROJECT / name).read_bytes() == (ORIGINAL / name).read_bytes()


def project_tests(changes=None):
    """Run the project's own tests on a copy. changes maps a file to its new text. Returns (passed, how many ran)."""
    with tempfile.TemporaryDirectory() as place:
        copy = Path(place) / "copy"
        shutil.copytree(PROJECT, copy, ignore=shutil.ignore_patterns("__pycache__"))
        for name, text in (changes or {}).items():
            (copy / name).write_text(text)
        run = subprocess.run([sys.executable, "-B", "-m", "unittest"], cwd=copy, capture_output=True, text=True, timeout=30)
    count = re.search(r"Ran (\d+) test", run.stderr)
    return run.returncode == 0, int(count[1]) if count else 0


def finish():
    result = unittest.main(argv=["check"], exit=False).result
    if result.wasSuccessful() and result.testsRun:
        print(PASSED)
