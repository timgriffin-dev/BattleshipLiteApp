#!/usr/bin/env bash
# E3: a full scripted game runs on the installed .NET 10 runtime, without roll-forward,
# and Alice wins after sinking Bob's 5 ships in 5 shots.
set -uo pipefail
unset DOTNET_ROLL_FORWARD
input=$(printf '%s\n' Alice A1 A2 A3 A4 A5  Bob B1 B2 B3 B4 B5 \
  B1 C1 B2 C2 B3 C3 B4 C4 B5  no)
out=$(echo "$input" | dotnet run --project BattleshipLite 2>&1); code=$?
for want in "Admiral Alice rules the seas." "Alice took 5 shots." "Thank you for playing!"; do
  echo "$out" | grep -qF "$want" || { echo "$out" | tail -15; echo "FAIL: missing \"$want\" (exit $code)"; exit 1; }
done
[ $code -eq 0 ] || { echo "FAIL: game exited $code"; exit 1; }
echo "OK: scripted game finished with Alice as winner"
