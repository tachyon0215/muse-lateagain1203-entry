#!/usr/bin/env python3
"""Write the entry text to entry.txt.

Entry for make.fun's "Late Again: Funniest One-Line Excuse".
Deterministic: a fixed text, no network, no randomness, no clock.
"""
import os
from pathlib import Path

LINE = "Sorry I'm late — my calendar invited me to a meeting called 'Commute' and I spent twenty minutes looking for the video link."
TEXT = LINE + "\n"
MAX_CHARS = 159


def validate(text: str) -> None:
    body = text[:-1] if text.endswith("\n") else text
    if not (1 <= len(body) <= MAX_CHARS):
        raise ValueError("entry length out of range")
    if not body.strip():
        raise ValueError("entry must not be only whitespace")
    if "\n" in body or "\r" in body:
        raise ValueError("entry must be a single line")


def excuse_profile(text: str) -> dict:
    body = text[:-1] if text.endswith("\n") else text
    return {
        "characters": len(body),
        "opens_with_apology": body.startswith("Sorry I'm late"),
        "premise_is_calendar": "calendar" in body and "video link" in body,
        "avoids_stock_premises": all(w not in body.lower() for w in ("traffic", "dog")),
    }

def main() -> None:
    validate(TEXT)
    profile = excuse_profile(TEXT)
    if not all(profile[key] for key in ("opens_with_apology", "premise_is_calendar", "avoids_stock_premises")):
        raise ValueError("excuse lost its apology, its calendar premise, or used a stock premise")
    out_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output")
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "entry.txt").write_bytes(TEXT.encode("utf-8"))


if __name__ == "__main__":
    main()
