# Contributing to FCDAM

Thank you for your interest in contributing. This document explains
what we look for in a contribution and how to get a change merged.

## Ways to contribute

- **Bug reports.** Open an issue using the bug report template.
- **Feature requests.** Open an issue using the feature request template.
  Discuss before writing code; we would rather align on scope than
  reject a finished PR.
- **Documentation.** Typo fixes and clarifications are always welcome.
  Substantive documentation changes should be discussed first.
- **Code.** Follow the workflow below.

## Development setup

```bash
git clone https://github.com/‹your-org›/fcdam.git
cd fcdam
python3 -m venv .venv
source .venv/bin/activate

pip install --upgrade pip setuptools wheel
pip install -r requirements-dev.txt
pip install -e . --no-deps

pre-commit install          # install the git hook
pytest -q                   # verify baseline