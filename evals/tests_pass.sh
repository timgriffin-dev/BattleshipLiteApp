#!/usr/bin/env bash
# E1: the GameLogic unit tests build and pass, and there are at least 6 of them.
# Checking the count matters: `dotnet test` on a project or filter with no tests still exits 0.
set -uo pipefail
out=$(dotnet test BattleshipLiteLogic.Tests 2>&1); code=$?
echo "$out" | tail -5
[ $code -eq 0 ] || { echo "FAIL: dotnet test exited $code"; exit 1; }
passed=$(echo "$out" | grep -oE 'Passed: +[0-9]+' | grep -oE '[0-9]+' | tail -1)
[ "${passed:-0}" -ge 6 ] || { echo "FAIL: expected >= 6 passing tests, saw ${passed:-none}"; exit 1; }
echo "OK: $passed tests passed"
