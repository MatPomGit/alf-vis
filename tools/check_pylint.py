"""Reject new Pylint diagnostics without hiding the existing technical debt."""

from collections import Counter
import json
from pathlib import Path
import re
import subprocess
import sys

BASELINE = Path(__file__).with_name("pylint-baseline.json")
DIAGNOSTIC = re.compile(r"^(.+?):\d+:\d+: ([A-Z]\d{4}): (.*)$")
STATUS_BITS = {"F": 1, "E": 2, "W": 4, "R": 8, "C": 16}


def parse_report(report: str) -> tuple[Counter[str], int]:
    """Collect diagnostic identities, ignoring line shifts, and exit bits."""
    findings: Counter[str] = Counter()
    status = 0
    for line in report.splitlines():
        match = DIAGNOSTIC.fullmatch(line)
        if match:
            path, code, message = match.groups()
            findings[f"{path} | {code} | {message.rstrip()}"] += 1
            status |= STATUS_BITS[code[0]]
    return findings, status


def lint() -> subprocess.CompletedProcess[str]:
    """Use the original tracked-file scope and the original OpenCV option."""
    tracked = subprocess.check_output(
        [
            "git", "ls-files", "-z", "*.py",
            ":!tools/lib_ros_probe.py", ":!tools/check_pylint.py",
        ]
    )
    files = [path.decode("utf-8") for path in tracked.split(b"\0") if path]
    if not files:
        raise RuntimeError("No tracked Python files to lint")
    return subprocess.run(
        [
            sys.executable, "-m", "pylint", "--output-format=text",
            "--extension-pkg-allow-list=cv2",
            "--msg-template={path}:{line}:{column}: {msg_id}: {msg} ({symbol})",
            *files,
        ],
        capture_output=True, text=True, check=False,
    )


def main() -> int:
    """Fail on new findings, fatal diagnostics or an unexpected tool exit."""
    expected = Counter(json.loads(BASELINE.read_text(encoding="utf-8"))["diagnostics"])
    result = lint()
    print(result.stdout, end="")
    if result.stderr:
        print(result.stderr, file=sys.stderr, end="")
    actual, status = parse_report(result.stdout)
    if result.returncode != status or status & 1 or result.stderr:
        print("Pylint execution failed or produced unexpected output", file=sys.stderr)
        return 1
    added = actual - expected
    for diagnostic, count in sorted(added.items()):
        print(f"NEW ({count}): {diagnostic}")
    print(
        f"Existing diagnostics: {sum((actual & expected).values())}; "
        f"resolved: {sum((expected - actual).values())}; new: {sum(added.values())}"
    )
    return int(bool(added))


if __name__ == "__main__":
    sys.exit(main())
