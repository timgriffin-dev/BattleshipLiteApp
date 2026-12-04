#!/usr/bin/env bash
# E2: every project targets net10.0.
# Control: the check must find the 3 known projects, so a broken search can't pass by finding nothing.
set -uo pipefail
mapfile -t projects < <(find . -name '*.csproj' -not -path '*/bin/*' -not -path '*/obj/*')
[ "${#projects[@]}" -ge 3 ] || { echo "FAIL: control: expected >= 3 csproj files, found ${#projects[@]}"; exit 1; }
bad=0
for p in "${projects[@]}"; do
  tf=$(grep -oE '<TargetFramework>[^<]+' "$p" | sed 's/<TargetFramework>//')
  echo "$p: ${tf:-none}"
  [ "$tf" = "net10.0" ] || bad=1
done
[ $bad -eq 0 ] || { echo "FAIL: not every project targets net10.0"; exit 1; }
echo "OK: ${#projects[@]} projects on net10.0"
