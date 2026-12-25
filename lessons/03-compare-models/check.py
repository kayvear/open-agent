"""Test a model's three answers to question 3, asking before running each one.

Usage: uv run check.py answers/<file>.md
"""

import re
import subprocess
import sys
import tempfile
from pathlib import Path

CHECKS = """
assert minutes("2h") == 120, "2h should be 120"
assert minutes("45m") == 45, "45m should be 45"
assert minutes("1h30m") == 90, "1h30m should be 90"
assert minutes("1h 30m") == 90, "1h 30m should be 90"
for bad in ("", "30", "1h30", "m", "soon"):
    try:
        minutes(bad)
    except ValueError:
        continue
    raise AssertionError(f"accepted {bad!r}")
"""


def find_answers(text):
    """Return (run number, answer) for each run of question 3."""
    pattern = r"^## 3\. .+?, run (\d+)\n(.+?)(?=^## \d+\. .+?, run \d+$|\Z)"
    return re.findall(pattern, text, flags=re.M | re.S)


def find_code(answer):
    """Return the first code block that defines minutes(), or None."""
    blocks = re.findall(r"^```\w*\n(.+?)^```", answer, flags=re.M | re.S)
    if not blocks:  # some models send bare code: take everything after the _stats_ line
        blocks = [re.split(r"^_.+_$", answer, maxsplit=1, flags=re.M)[-1].strip() + "\n"]
    return next((block for block in blocks if "def minutes" in block), None)


def test(code):
    """Run the code and checks as a separate program, without our settings or keys."""
    with tempfile.TemporaryDirectory() as folder:
        script = Path(folder) / "answer.py"
        script.write_text(code + CHECKS)
        try:
            result = subprocess.run(
                [sys.executable, "-I", str(script)],
                cwd=folder, env={}, capture_output=True, text=True, timeout=10,
            )
        except subprocess.TimeoutExpired:
            return "FAILED: still running after 10 seconds"
    if result.returncode == 0:
        return "PASSED every check"
    lines = result.stderr.strip().splitlines()
    return f"FAILED: {lines[-1] if lines else 'no error message'}"


def main():
    if len(sys.argv) != 2:
        sys.exit("Usage: uv run check.py answers/<file>.md")
    results = []
    for run, answer in find_answers(Path(sys.argv[1]).read_text()):
        code = find_code(answer)
        if code is None:
            results.append((run, "no code block with minutes() found: check it by hand"))
            continue
        print(f"\n===== run {run} =====\n{code}")
        reply = input("Read the code above. Run it? [y/N] ")
        results.append((run, test(code) if reply.strip().lower() == "y" else "skipped"))
    print("\nResults")
    for run, result in results:
        print(f"  run {run}: {result}")


if __name__ == "__main__":
    main()
