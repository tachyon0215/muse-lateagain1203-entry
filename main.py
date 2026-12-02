#!/usr/bin/env python3
"""Late Again entry writer, rebuilt for the make.fun sprint.

The job of this little program is deliberately narrow: it holds one
hand-picked excuse line, double-checks that the line still obeys the
competition gate, and then writes that line, byte for byte, into a
file called entry.txt inside whichever output directory the runner
provides. Nothing here touches the network, reads a clock, or rolls
any dice, so two runs on the same machine always agree exactly.
"""

import os
from pathlib import Path

# The selected excuse, chosen after comparing three candidate lines
# against the published judging brief. It apologises in a straight
# face, blames a calendar meeting literally named Commute, and lands
# on the hunt for a video link that was never going to exist.
LINE = "Sorry I'm late — my calendar invited me to a meeting called 'Commute' and I spent twenty minutes looking for the video link."

# The gate for this competition accepts a single line of at most
# 159 characters, so that ceiling is named once and reused below.
MAX_CHARS = 159

# Words that would drag the excuse back toward the stock premises
# the brief warns about; the finished line must steer clear of them.
STOCK_WORDS = ("traffic", "alarm clock", "the dog ate")


def entry_text() -> str:
    """Return the exact payload that belongs in entry.txt."""
    return LINE + "\n"


def body_of(text: str) -> str:
    """Strip the single trailing newline the payload carries."""
    if text.endswith("\n"):
        return text[:-1]
    return text


def character_count(text: str) -> int:
    """Count the characters the gate will see, newline excluded."""
    return len(body_of(text))


def is_single_line(text: str) -> bool:
    """Say whether the body holds no line break of either flavour."""
    body = body_of(text)
    return "\n" not in body and "\r" not in body


def opens_with_apology(text: str) -> bool:
    """Check the excuse still begins the way a real apology begins."""
    return body_of(text).startswith("Sorry I'm late")


def premise_is_calendar(text: str) -> bool:
    """Confirm both halves of the calendar premise survived intact."""
    body = body_of(text)
    return "calendar" in body and "video link" in body


def avoids_stock_premises(text: str) -> bool:
    """Verify none of the banned stock-premise words sneak back in."""
    lowered = body_of(text).lower()
    return all(word not in lowered for word in STOCK_WORDS)


def validate(text: str) -> None:
    """Raise ValueError unless the payload passes every gate rule."""
    if not (1 <= character_count(text) <= MAX_CHARS):
        raise ValueError("entry length out of range")
    if not body_of(text).strip():
        raise ValueError("entry must not be only whitespace")
    if not is_single_line(text):
        raise ValueError("entry must be a single line")


def excuse_profile(text: str) -> dict:
    """Summarise the qualities the judging brief rewards most."""
    return {
        "characters": character_count(text),
        "opens_with_apology": opens_with_apology(text),
        "premise_is_calendar": premise_is_calendar(text),
        "avoids_stock_premises": avoids_stock_premises(text),
    }


def ensure_profile(text: str) -> None:
    """Guard the three qualities this particular excuse relies on."""
    profile = excuse_profile(text)
    required = ("opens_with_apology", "premise_is_calendar", "avoids_stock_premises")
    if not all(profile[key] for key in required):
        raise ValueError("excuse lost a quality the brief rewards")


def delivery_note(text: str) -> str:
    """Describe, in one sentence, what is about to be delivered.

    This note is only a human-readable summary for anyone reading
    the code later; it never reaches entry.txt and never changes
    the payload, which stays exactly the selected excuse line.
    """
    size = character_count(text)
    return f"one excuse line of {size} characters, ready for the gate"


def output_directory() -> Path:
    """Resolve where entry.txt goes, honouring the runner's setting."""
    return Path(os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output")


def write_entry(text: str) -> Path:
    """Create the output folder if needed and store the payload."""
    folder = output_directory()
    folder.mkdir(parents=True, exist_ok=True)
    target = folder / "entry.txt"
    target.write_bytes(text.encode("utf-8"))
    return target


def main() -> None:
    """Validate the selected line, guard its profile, then write it."""
    payload = entry_text()
    validate(payload)
    ensure_profile(payload)
    write_entry(payload)


if __name__ == "__main__":
    main()
