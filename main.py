#!/usr/bin/env python3
"""Write one line spoken by the fridge light at 3 a.m.

The whole entry is a single line. Keeping the text in one constant
makes the output deterministic: every run writes exactly the same
line, with no randomness, no network access, and no third-party
packages.
"""

import os
import stat
import tempfile
from pathlib import Path

# Gate limit from the competition rules: at most 160 characters. The
# brief also requires the specific leftover, the excuse made in the
# moment, and who gets blamed at breakfast.
MAX_CHARACTERS = 160
REQUIRED = ("leftover", "blame", "breakfast")

LINE = (
    "3 a.m.: you ate your sister's leftover lasagna, whispered "
    "'evening it out,' and will blame the dog at breakfast — "
    "the dog can't open me, and I lit your face."
)


def check_line(text: str) -> None:
    """Fail loudly rather than emit an entry the gate would reject."""
    if not text or text != text.strip():
        raise ValueError("line must be non-empty with no surrounding space")
    if "\n" in text or "\r" in text:
        raise ValueError("line must be a single line")
    if len(text) > MAX_CHARACTERS:
        raise ValueError(f"line is {len(text)} characters, limit is {MAX_CHARACTERS}")
    for word in REQUIRED:
        if word not in text:
            raise ValueError(f"line must mention {word!r}")
    if not text.endswith("."):
        raise ValueError("line must be a complete sentence")


def output_path() -> Path:
    """Resolve the entry file, honouring the grader's override variable."""
    directory = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    return Path(directory) / "entry.txt"


def write_entry(destination: Path, text: str) -> None:
    """Write atomically, then make the result readable by any user.

    The temporary file lives in the destination directory so os.replace
    is a same-filesystem rename. mkstemp creates it mode 0600, so an
    explicit chmod to 0644 after the rename is essential: the grader
    may read the file as a different user than the one running this.
    """
    destination.parent.mkdir(parents=True, exist_ok=True)
    handle, temporary_name = tempfile.mkstemp(
        dir=destination.parent, prefix=".entry-", suffix=".tmp"
    )
    try:
        with os.fdopen(handle, "w", encoding="utf-8", newline="\n") as stream:
            stream.write(text + "\n")
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(temporary_name, destination)
    except BaseException:
        # Never leave a half-written temp file behind on failure.
        try:
            os.unlink(temporary_name)
        except FileNotFoundError:
            pass
        raise
    os.chmod(destination, stat.S_IRUSR | stat.S_IWUSR | stat.S_IRGRP | stat.S_IROTH)


def main() -> None:
    check_line(LINE)
    write_entry(output_path(), LINE)


if __name__ == "__main__":
    main()
