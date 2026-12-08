#!/usr/bin/env python3
"""BTC Tomorrow: Sharpest Price Call Wins.

Writes tomorrow's BTC price call (Wednesday 9 December 2026) to
/output/entry.txt. Deterministic, standard library only, no network.

Thesis (decided 8 Dec 2026 from live market context): BTC sits near
$47,800 after rebounding ~17% from Saturday's $40,800 low, a bounce that
came on thin weekend flow while US spot BTC ETFs bled a record $1.8B in
a week. Tomorrow the Dec 9 FOMC delivers the widely expected 25bp hike
and Chair Warsh's new dot plot is expected to signal further tightening
in 2027. Hawkish dots revive risk-off and extend the ETF outflow rout,
so the bounce fails and BTC falls back toward $43,000. The call dies on
a daily close above $50,000, the round number lost on Friday.
"""

import os
import re
import sys

# --- Call parameters: one committed thesis, no hedging. ---
TARGET_PRICE = "$43,000"        # where BTC heads tomorrow
INVALIDATION_PRICE = "$50,000"  # a daily close above this kills the call
CATALYST = "Dec 9 FOMC"         # the named event inside the next 24 hours
OUTFLOW = "$1.8B"               # last week's record net spot-ETF outflow

# Sentence templates. Placeholders keep the numbers in exactly one place
# (the constants above) so the call can never drift between sentences.
SENTENCE_ONE = (
    "Tomorrow BTC falls back toward {target} as the {catalyst} delivers "
    "the expected 25bp hike and Warsh's hawkish dot plot extends last "
    "week's record {outflow} spot ETF outflow rout."
)
SENTENCE_TWO = (
    "The call is dead if BTC closes the day above {invalidation}."
)

# Words that would turn a committed call into a hedge. The validator
# refuses the text if any of them slips in.
HEDGE_WORDS = ("maybe", "could", "might", "possibly", "or higher",
               "on the other hand", "either way")

# Words pointing the opposite way from the thesis. A call that names
# both a fall and a rally is two calls bolted together, not one thesis,
# so the validator refuses the text if any of them slips in.
CONTRARY_WORDS = ("rises", "rallies", "climbs", "surges", "breaks out")


def assemble_call():
    """Build the two-sentence call from the thesis constants."""
    first = SENTENCE_ONE.format(
        target=TARGET_PRICE, catalyst=CATALYST, outflow=OUTFLOW,
    )
    second = SENTENCE_TWO.format(invalidation=INVALIDATION_PRICE)
    return first + " " + second


def count_sentences(text):
    """Count sentences by terminal punctuation followed by whitespace.

    A plain split on "." would miscount decimals such as "$1.8B", so
    only a terminator followed by whitespace (or the end of the text)
    ends a sentence.
    """
    parts = [p for p in re.split(r"(?<=[.!?])\s+", text.strip())
             if p.strip()]
    return len(parts)


def validate_call(text):
    """Gate the call the way the house gate does, plus a hedge check.

    Returns a list of problems; an empty list means the call is valid.
    """
    problems = []
    if not text or not text.strip():
        problems.append("call is empty or only whitespace")
    if not 1 <= len(text) <= 400:
        problems.append(
            "characters: %d (must be 1-400)" % len(text)
        )
    if count_sentences(text) != 2:
        problems.append(
            "sentences: %d (must be exactly 2)" % count_sentences(text)
        )
    for required in (TARGET_PRICE, INVALIDATION_PRICE, "FOMC", "BTC"):
        if required not in text:
            problems.append("missing required element: %s" % required)
    lowered = text.lower()
    for word in HEDGE_WORDS:
        if word in lowered:
            problems.append("hedged wording present: %s" % word)
    for word in CONTRARY_WORDS:
        if word in lowered:
            problems.append("contradictory direction present: %s" % word)
    return problems


def main():
    """Assemble, validate, then write the call to the output file."""
    call = assemble_call()
    problems = validate_call(call)
    if problems:
        print("VALIDATION FAILED:", file=sys.stderr)
        for problem in problems:
            print("  - " + problem, file=sys.stderr)
        print("Call was: %s" % call, file=sys.stderr)
        return 1

    # The grader reads /output/entry.txt. OUTPUT_DIR exists only so a
    # local run can be verified without touching /output; the default
    # path is always used when the variable is unset.
    out_dir = os.environ.get("OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    out_path = os.path.join(out_dir, "entry.txt")
    with open(out_path, "w", encoding="utf-8") as handle:
        handle.write(call + "\n")

    print("Wrote %d characters to %s" % (len(call), out_path))
    print(call)
    return 0


if __name__ == "__main__":
    sys.exit(main())
