"""Write the cron job confession to /output/entry.txt.

The confession is an incident report about a monthly report that ran
every minute: 1,440 runs in a day, each certifying zero incidents, and
the report itself filed as incident #1,441. The punchline lands last,
in the final words, and the whole excuse stays inside 140 characters.

Stdlib only. Deterministic: the same bytes on every run.
"""

import os
import tempfile

ENTRY = "Incident report: the monthly report ran every minute today, 1,440 runs, each certifying zero incidents. Incident #1,441 is this report."

MAX_CHARS = 140
# One run a minute for a day, then this report counts itself as the next.
RUNS_PER_DAY = 24 * 60

OUTPUT_DIR = "/output"
OUTPUT_PATH = os.path.join(OUTPUT_DIR, "entry.txt")


def validate_entry():
    """Fail loudly if the confession breaks the gate or its own maths."""
    if not 1 <= len(ENTRY) <= MAX_CHARS:
        raise SystemExit(
            "entry must be 1-%d characters, got %d" % (MAX_CHARS, len(ENTRY))
        )
    if "\n" in ENTRY or "\r" in ENTRY:
        raise SystemExit("entry must be a single line")
    if not ENTRY.strip():
        raise SystemExit("entry must not be only white space")
    # The joke's arithmetic must stay honest: 1,440 runs, then #1,441.
    if "{:,}".format(RUNS_PER_DAY) not in ENTRY:
        raise SystemExit("entry must name the 1,440 runs")
    if "#{:,}".format(RUNS_PER_DAY + 1) not in ENTRY:
        raise SystemExit("entry must count itself as incident #1,441")


def main():
    validate_entry()
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    fd, tmp_path = tempfile.mkstemp(
        dir=OUTPUT_DIR, prefix=".entry-", suffix=".tmp"
    )
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as f:
            f.write(ENTRY)
        # A 0600 entry.txt is UNREADABLE to the grader: chmod BEFORE replace.
        os.chmod(tmp_path, 0o644)
        os.replace(tmp_path, OUTPUT_PATH)
    except BaseException:
        try:
            os.unlink(tmp_path)
        except OSError:
            pass
        raise
    # Verify the committed file round-trips byte-identical to ENTRY.
    with open(OUTPUT_PATH, "rb") as f:
        written = f.read()
    if written != ENTRY.encode("utf-8"):
        raise SystemExit(
            "verification failed: /output/entry.txt bytes do not match ENTRY"
        )


if __name__ == "__main__":
    main()
