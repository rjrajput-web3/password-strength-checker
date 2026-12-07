# password-strength-checker

Check the strength of a password and explain how to improve it. A small
stdlib-only Python CLI — no dependencies to install.

## What it does

Scores a password from 0 to 100 based on length, character variety
(lowercase, uppercase, digits, symbols) and estimated entropy, then lists
concrete fixes: add a character class, make it longer, drop a common
password or a simple sequence like `123`.

Exit code is `0` when the password scores **Strong** (60+) or better, and
`1` otherwise, so you can use it to gate scripts and CI checks.

## Requirements

Python 3.8 or newer. Nothing else.

## Usage

```bash
# Check a password directly
python password_strength.py 'MyP@ssw0rd!'

# Prompt securely (nothing is echoed to the screen)
python password_strength.py

# Machine-readable output
python password_strength.py --json 'MyP@ssw0rd!'
```

## Example output

```text
$ python password_strength.py 'MyP@ssw0rd!'
Score:   97/100 (Very strong)
Length:  11 characters
Entropy: 72.3 bits
Feedback:
  - Good password. Consider a passphrase for even more strength.
```

```text
$ python password_strength.py 'password'
Score:   0/100 (Very weak)
Length:  8 characters
Entropy: 0.0 bits
Feedback:
  - This password is on the list of most common passwords.
```

```text
$ python password_strength.py --json 'hello123'
{
  "score": 46,
  "verdict": "Fair",
  "length": 8,
  "entropy_bits": 41.4,
  "feedback": [
    "Add uppercase characters.",
    "Add symbols characters.",
    "Avoid simple sequences like 123 or abc."
  ]
}
```

## Notes

- The password is never written to disk or sent anywhere; the check runs
  entirely on your machine.
- The built-in list of common passwords is small on purpose. Extend
  `COMMON_PASSWORDS` in `password_strength.py` for stricter checks.
- A score is a guide, not a guarantee. A long, unique passphrase beats a
  short, clever-looking password every time.
