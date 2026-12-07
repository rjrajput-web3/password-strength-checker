#!/usr/bin/env python3
"""Check the strength of a password and explain the score.

Stdlib only. Reads the password from the command line or, if no argument
is given, prompts for it without echoing (getpass).

Usage:
    python password_strength.py 'MyP@ssw0rd!'
    python password_strength.py --json 'MyP@ssw0rd!'
    python password_strength.py          # prompts securely

Exit code is 0 when the password scores Strong or better, 1 otherwise,
so the tool can gate scripts and CI checks.
"""

import argparse
import getpass
import json
import math
import re
import sys

# A small list of the most common passwords. Any password on this list
# scores 0 no matter how it looks. Extend it for your own use.
COMMON_PASSWORDS = {
    "password", "123456", "123456789", "12345678", "12345", "1234567",
    "qwerty", "abc123", "111111", "123123", "admin", "letmein",
    "welcome", "monkey", "dragon", "football", "iloveyou", "master",
    "sunshine", "princess", "password1", "1234", "1234567890",
}

# Character classes and the size of the pool each one adds.
CLASSES = [
    ("lowercase", r"[a-z]", 26),
    ("uppercase", r"[A-Z]", 26),
    ("digits", r"[0-9]", 10),
    ("symbols", r"[^a-zA-Z0-9]", 33),
]

VERDICTS = [
    (80, "Very strong"),
    (60, "Strong"),
    (40, "Fair"),
    (20, "Weak"),
    (0, "Very weak"),
]


def check(password):
    """Score a password from 0 to 100 and list what holds it back."""
    feedback = []

    if password in COMMON_PASSWORDS:
        return {
            "score": 0,
            "verdict": "Very weak",
            "length": len(password),
            "entropy_bits": 0.0,
            "feedback": ["This password is on the list of most common passwords."],
        }

    length = len(password)
    present = [(name, pool) for name, pattern, pool in CLASSES
               if re.search(pattern, password)]
    pool_size = sum(pool for _, pool in present)
    entropy = round(length * math.log2(pool_size), 1) if pool_size else 0.0

    score = 0
    # Length: up to 40 points, full marks at 16+ characters.
    score += min(40, length * 2) if length >= 8 else max(0, length * 2 - 8)
    # Variety: 15 points per character class used, up to 45.
    score += 15 * len(present)
    # Entropy bonus: up to 15 points for 60+ bits of entropy.
    score += min(15, int(entropy // 4))

    if length < 8:
        feedback.append("Use at least 8 characters (12 or more is better).")
    for name, _, _ in CLASSES:
        if name not in [n for n, _ in present]:
            feedback.append(f"Add {name} characters.")
    if re.search(r"(.)\1\1", password):
        feedback.append("Avoid three or more repeated characters in a row.")
        score = max(0, score - 10)
    if re.search(r"(012|123|234|345|456|567|678|789|abc|bcd|qwe)", password.lower()):
        feedback.append("Avoid simple sequences like 123 or abc.")
        score = max(0, score - 10)
    if not feedback:
        feedback.append("Good password. Consider a passphrase for even more strength.")

    score = max(0, min(100, score))
    verdict = next(v for threshold, v in VERDICTS if score >= threshold)
    return {
        "score": score,
        "verdict": verdict,
        "length": length,
        "entropy_bits": entropy,
        "feedback": feedback,
    }


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Score a password and explain how to improve it.")
    parser.add_argument("password", nargs="?",
                        help="password to check (omit to be prompted securely)")
    parser.add_argument("--json", action="store_true",
                        help="print the result as JSON")
    args = parser.parse_args(argv)

    password = args.password
    if password is None:
        try:
            password = getpass.getpass("Password: ")
        except (EOFError, KeyboardInterrupt):
            print("error: no password entered", file=sys.stderr)
            return 2
    if not password:
        print("error: empty password", file=sys.stderr)
        return 2

    result = check(password)
    if args.json:
        print(json.dumps(result, indent=2))
    else:
        print(f"Score:   {result['score']}/100 ({result['verdict']})")
        print(f"Length:  {result['length']} characters")
        print(f"Entropy: {result['entropy_bits']} bits")
        print("Feedback:")
        for line in result["feedback"]:
            print(f"  - {line}")
    return 0 if result["score"] >= 60 else 1


if __name__ == "__main__":
    raise SystemExit(main())
