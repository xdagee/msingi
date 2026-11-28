# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

Msingi is a Go TUI that scaffolds AI-agent context files (AGENTS.md, CLAUDE.md, skills, plans, etc.) into a target project. `AGENTS.md` is the canonical contributor doc; read it for the full constraint list. The essentials are below.

## Commands

```bash
go run main.go                                   # launch TUI wizard
go run main.go --dry-run --verbose --template-dir ./templates   # no disk writes; templates hot-reloaded from disk
go test ./...
go test ./internal/engine/...                    # also: ./internal/builders/... ./internal/tui/... ./internal/generator/...
go test ./internal/builders -run TestName        # single test
bash -n msingi.sh                                # required after any .sh edit
go build -o msingi.exe                           # (or `-o msingi` off Windows) needed before the parity suite
python3 tests/test_suite.py                      # 3-way Bash/PowerShell/Go parity; binary from $MSINGI_BIN or repo root; needs bash, pwsh
python3 scripts/check_version.py                 # version must match across 5 files
```

CI (`.github/workflows/ci.yml`) runs vet, tests, `bash -n`, the version check and the parity suite on every PR.

Headless probe of one builder (no TUI):

```bash
go run main.go --test-harness --builder=<name> --project=X [--agent-id=..] [--skill-id=..]   # names: switch in main.go
```

## Architecture

Flow: `main.go` (flags, `go:embed templates/* agents.json skills.json`) → `internal/tui` (Bubble Tea wizard collects choices) → `internal/generator` (only package that writes disk) → calls `internal/builders` (`Build*Md` functions return file content) → which use `internal/engine` (`{{TOKEN}}` substitution only; also skill/stack inference).

- Output-content changes belong in `internal/builders/` or `templates/*.md`, never in the TUI or generator.
- `internal/models` parses the embedded `agents.json` / `skills.json` registries (kebab-case IDs, ≤40 chars).
- `--template-dir` swaps the embedded template FS for a disk directory.

## Three-implementation parity (the main trap)

Go is canonical. `msingi.sh` (lightweight stub) and `msingi.ps1` (legacy reference) must produce byte-identical output for every `Build*` change. Edit Go first, mirror to both scripts, then run `tests/test_suite.py`. Do not commit on red. Procedure: `.agent/workflows/dual-script-parity.md`.

Script constraints:
- `msingi.ps1`: CRLF line endings; here-string closer `"@` at column 0; no backtick escapes inside here-strings (use `$(...)`).
- `msingi.sh`: no `set -e`; use `((i++)) || true`; every `grep` inside `$()` needs an `|| echo ""` fallback; `local` only inside functions.

## Other rules

- Version string lives in five places, bump together: `main.go` (`const version`), `msingi.sh` (`VERSION`), `msingi.ps1` (`$VERSION`), `install.ps1`, README badge. See `.agent/workflows/version-bump.md` and `release.md`.
- New skill: add to `skills.json` plus gotcha seeds in both scripts. New agent: add to `agents.json`; special-case `Build-AgentConfig` only for non-Markdown config.
- Do not alter the Sprint Contract, Context Anxiety Warning, Evaluator Pattern, Kairos Trajectory, or Auto-Dream Reflection blocks without review (`.agent/rules/research-patterns.md`).
- Further reading: `CONTRIBUTING.md`, `.agent/rules/` (coding, Windows compatibility, data integrity), `.agent/workflows/`, `docs/scaffold-spec.md` (what generated output must look like).
- `.claude/`, `build/` and built binaries are gitignored.
