#!/usr/bin/env python3
"""One Line to Your Boss You'd Never Send.

Deterministic composer: a small pool of candidate lines, each naming an
exact boss moment, is scored against the judge's brief in the brief's
order (a line to your boss, funniest on first read, specific moment,
relatable typed-and-deleted message, honest to the no-consequences
premise), and the best-scoring line is written to /output/entry.txt.

No randomness, no network, no clock: the same input always produces the
same output byte for byte.
"""

import os
import sys

# Candidate lines. Each is scored below; the winner is picked by score,
# ties broken by list order. The crowded angles named in the brief and
# visible across the field are excluded or scored down: the 2am ping,
# the renamed final_v7_REAL file, the nephew's promotion, the stolen
# all-hands idea, "per my last email", the Friday 6pm "quick question",
# and the meeting that could have been an email. The winner names a
# moment none of those touch: the "we're a family" speech arriving
# inside the layoff email itself.
CANDIDATES = [
    # 1. WINNER. The family speech meets the layoff email: a precise
    # timestamp (Friday, 11:47 p.m.), two concrete tells (HR cc'd, badge
    # disabled by Monday), and the snap that families do neither. It
    # reads exactly like the reply typed, stared at, and deleted.
    "You wrote 'we're a family here' in the layoff email you sent "
    "Friday at 11:47 p.m. \u2014 families don't usually cc HR and "
    "disable your badge by Monday.",
    # 2. Approved PTO, invaded anyway. Specific and relatable, and the
    # out-of-office line lands, but beach-photo texting is a softer
    # grievance than a layoff and the twist is gentler.
    "Thanks for approving my PTO, then texting 'quick q' under my "
    "beach photo \u2014 even my out-of-office reply has better "
    "boundaries than you.",
    # 3. Review versus raise. The numbers do the work and it is honest,
    # but performance-review jokes are a well-worked seam and it names
    # a season, not one exact moment.
    "My review said 'exceeds expectations' and my raise said 1.8%, so "
    "apparently expectations were doing a lot of unpaid overtime.",
    # 4. The meeting about meetings. Relatable, but it is the generic
    # work joke the brief warns against, with no single true detail.
    "You scheduled a meeting to discuss reducing meetings, sent 14 "
    "follow-ups about it, then asked why the actual work is late.",
    # 5. The renamed file, kept only as the foil it is: the brief
    # itself lists final_v7_REAL, so half the field is standing here.
    "final_v7_REAL has had more promotions this year than I have, and "
    "you renamed it again at midnight like that counts as leadership.",
    # 6. The 2am ping, also the brief's own example: true, but the
    # most crowded angle in the field, scored down on specificity.
    "Your 2 a.m. 'u up?' was about a spreadsheet, which somehow makes "
    "it worse than every other 2 a.m. text I have ever received.",
]

# Rubric weights, in the judge brief's order.
WEIGHTS = {
    "boss": 3.0,       # a line said to your boss, no consequences
    "humour": 2.5,     # funniest on first read, no explanation needed
    "specific": 2.0,   # names an exact boss moment, one true detail
    "relatable": 1.5,  # the typed-and-deleted message everyone knows
    "honest": 1.0,     # what you would actually say, not corporate-safe
}

# Per-candidate sub-scores (0..1) against the five criteria, with the
# reasoning recorded in the comments above each candidate. Totals:
#   1: 3*1  + 2.5*1  + 2*1  + 1.5*1  + 1*1  = 10.00 <- winner
#   2: 3*1  + 2.5*.8 + 2*.9  + 1.5*.9 + 1*.8 =  8.95
#   3: 3*1  + 2.5*.8 + 2*.7  + 1.5*.8 + 1*.9 =  8.50
#   4: 3*1  + 2.5*.7 + 2*.5  + 1.5*.9 + 1*.7 =  7.80
#   5: 3*1  + 2.5*.7 + 2*.9  + 1.5*.7 + 1*.8 =  8.40
#   6: 3*1  + 2.5*.8 + 2*.6  + 1.5*.8 + 1*.8 =  8.20
SCORES = [
    {"boss": 1.0, "humour": 1.0, "specific": 1.0, "relatable": 1.0,
     "honest": 1.0},
    {"boss": 1.0, "humour": 0.8, "specific": 0.9, "relatable": 0.9,
     "honest": 0.8},
    {"boss": 1.0, "humour": 0.8, "specific": 0.7, "relatable": 0.8,
     "honest": 0.9},
    {"boss": 1.0, "humour": 0.7, "specific": 0.5, "relatable": 0.9,
     "honest": 0.7},
    {"boss": 1.0, "humour": 0.7, "specific": 0.9, "relatable": 0.7,
     "honest": 0.8},
    {"boss": 1.0, "humour": 0.8, "specific": 0.6, "relatable": 0.8,
     "honest": 0.8},
]


def score(index: int) -> float:
    """Total score of candidate `index` against the rubric, 0..10."""
    return sum(WEIGHTS[k] * v for k, v in SCORES[index].items())


def pick() -> str:
    """Pick the best-scoring candidate; ties break by list order.

    Every candidate is held to the gate before it can win, so a future
    edit that pushes a line past 200 characters fails loudly here
    instead of silently shipping an invalid entry.
    """
    if len(CANDIDATES) != len(SCORES):
        raise SystemExit("candidate/score table mismatch")
    best_line, best_score = None, -1.0
    for i, line in enumerate(CANDIDATES):
        if not (1 <= len(line) <= 200) or "\n" in line or not line.strip():
            raise SystemExit("candidate %d fails the gate" % i)
        s = score(i)
        if s > best_score:
            best_line, best_score = line, s
    return best_line


def main() -> int:
    line = pick()
    # Gate check, mirroring the competition gate: UTF-8 text, 1-200 chars,
    # not whitespace-only, exactly one line.
    if not (1 <= len(line) <= 200):
        raise SystemExit("entry fails length gate: %d chars" % len(line))
    if not line.strip():
        raise SystemExit("entry is whitespace-only")
    if "\n" in line or "\r" in line:
        raise SystemExit("entry is not one line")
    line.encode("utf-8")
    out_dir = os.environ.get("OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.txt")
    # Single line, no trailing newline, UTF-8.
    with open(path, "w", encoding="utf-8", newline="") as f:
        f.write(line)
    return 0


if __name__ == "__main__":
    sys.exit(main())
