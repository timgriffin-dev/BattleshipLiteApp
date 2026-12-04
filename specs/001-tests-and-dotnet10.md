# 001: Unit tests and .NET 10

**Status:** done
**Progress:** 4 of 4 phases done
**Risk** (set by a person, not the agent):
- How bad if it's wrong? low
- How likely are the evals to miss a mistake? low

## Goal

Pin down how `GameLogic` behaves today with unit tests, then move every project from .NET 6 (out of support) to .NET 10, so the game builds and runs on a current SDK without roll-forward.

## Scope

- New xUnit project `BattleshipLiteLogic.Tests` (added to the solution) covering `GameLogic`:
  - placing a ship on a valid open square succeeds
  - placing a ship off the grid (e.g. `F1`, `A6`) fails
  - placing a second ship on the same square fails
  - a hit marks the opponent's ship `Sunk` and the shot `Hit`; a miss marks the shot `Miss`
  - the player is still active after 4 sinks and out after 5 (game ends)
  - shot count counts hits and misses, not empty squares
- Change `TargetFramework` from `net6.0` to `net10.0` in all three projects.
- Add the gitleaks pre-commit hook (`.githooks/pre-commit`, same as harness).
- Evals in `evals/` (listed in `evals/evals.toml`), run with harness's `run_evals.py`.

## Out of scope

- Changing game behaviour or fixing bugs the tests turn up (write them down under open questions instead).
- Tests for `ConsoleUI` beyond the scripted game in E3.
- Nullable reference types and other new-C# cleanups.
- CI.

## Done when

All evals pass with `python3 ~/code/harness/evals/run_evals.py` from the repo root. Each runs in a fresh copy of the repo (git-tracked and untracked files, minus ignored ones like `bin/` and `obj/`).

| ID | Checks | Run | Passes when | Fails today? |
|----|--------|-----|-------------|--------------|
| E1 | GameLogic unit tests pass | `evals/tests_pass.sh` | `dotnet test BattleshipLiteLogic.Tests` exits 0 **and** reports ≥ 6 passed | yes: project does not exist (MSB1009) |
| E2 | Every project targets net10.0 | `evals/targets_net10.sh` | Finds ≥ 3 csproj files (control) and each has `<TargetFramework>net10.0` | yes: all 3 are `net6.0` |
| E3 | Game runs end to end on .NET 10 | `evals/scripted_game.sh` | A scripted 2-player game on stdin, with `DOTNET_ROLL_FORWARD` unset, prints "Admiral Alice rules the seas.", "Alice took 5 shots." and "Thank you for playing!" and exits 0 | yes: exit 150, .NET 6 runtime not installed |
| E4 | Secret scan hook is committed | `evals/hook_installed.sh` | `.githooks/pre-commit` exists, is executable and runs gitleaks | yes: no hook |

Controls:

- **E1:** `dotnet test` exits 0 when there are no tests, so E1 also requires at least 6 passing.
- **E2:** a broken `find` would report "no bad projects", so E2 first requires finding all 3.
- **E3:** to show the script itself is right (and not only failing for lack of .NET 6), it was run once with `DOTNET_ROLL_FORWARD=Major` on today's code: it printed all three lines and exited 0.

## Phases

| # | What | Evals it moves to passing |
|---|------|---------------------------|
| 1 | Add the gitleaks hook | E4 |
| 2 | Move the three projects to net10.0 | E2, E3 |
| 3 | Add the test project and the 6 tests | E1 |
| 4 | Run all evals through the harness runner, mark the spec done | all |

## Decisions

| Decision | Choice | Why |
|----------|--------|-----|
| Test framework | xUnit | The most common choice for .NET, and the `dotnet new xunit` template works out of the box. |
| Upgrade order | Retarget, then add tests | Only the .NET 10 runtime is installed, so tests written on net6.0 couldn't run without roll-forward. GameLogic has no framework-specific code, so the retarget is low risk, and E3 checks the game still works. |
| How evals are listed | `evals/evals.toml`, one `[[eval]]` per check with `id`, `checks`, `run`, `timeout` | Readable, needs nothing outside Python's standard library, and a script per eval keeps the logic out of the TOML. |

## Open questions

| Question | Blocking? | Lean | Confidence | Impact if wrong |
|----------|-----------|------|------------|-----------------|
| Should `PlaceShip` with bad input (e.g. `"A"`, `"AA"`) throw, as it does today, or return false? | no | Keep today's behaviour, test that it throws, decide in a later spec | medium | low: ConsoleUI already catches it |

## Result

All 4 evals pass through the harness runner (`4 of 4 passed`). The test project has 13 cases (the 6 behaviours above, some as theories, plus malformed input throwing). Mutation check: breaking `PlayerStillActive` (`< 5` → `< 4`) and `GetShotCount` (count empty squares) made 2 tests fail, so the tests can catch real bugs. E2 now finds 4 projects, including the test project.
