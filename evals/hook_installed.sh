#!/usr/bin/env bash
# E4: the gitleaks pre-commit hook is in the repo and executable.
set -uo pipefail
test -x .githooks/pre-commit || { echo "FAIL: .githooks/pre-commit missing or not executable"; exit 1; }
grep -q gitleaks .githooks/pre-commit || { echo "FAIL: hook does not run gitleaks"; exit 1; }
echo "OK: gitleaks hook present"
