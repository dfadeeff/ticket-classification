"""Small smoke test for the rule-based classifier.

Run directly (no pytest needed):  python test_classifier.py
"""

import json
import os
from classifier import classify

EXPECTED = {
    "T-001": ("Platform", "P0"),
    "T-002": ("Development", "P2"),
    "T-003": ("Development", "P3"),
    "T-004": ("Development", "P1"),
    "T-005": ("IT", "P2"),
    "T-006": ("IT", "P0"),
    "T-007": ("Platform", "P3"),
    "T-008": ("Development", "P1"),
}


def main():
    path = os.path.join(os.path.dirname(__file__), "tickets.json")
    with open(path) as f:
        tickets = json.load(f)

    failures = 0
    print(f"{'ID':<6} {'TEAM':<12} {'PRI':<4} RESULT")
    for t in tickets:
        c = classify(t)
        exp_team, exp_pri = EXPECTED[t["id"]]
        ok = c["team"] == exp_team and c["priority"] == exp_pri
        if not ok:
            failures += 1
        status = "ok" if ok else f"FAIL (want {exp_team}/{exp_pri})"
        print(f"{c['id']:<6} {c['team']:<12} {c['priority']:<4} {status}")

    print()
    if failures:
        print(f"{failures} failure(s)")
        raise SystemExit(1)
    print(f"All {len(tickets)} tickets classified as expected.")


if __name__ == "__main__":
    main()