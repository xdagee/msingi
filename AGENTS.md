# AGENTS.md

Go is canonical. `msingi.sh` is a lightweight stub. `msingi.ps1` is legacy reference. The three must stay byte-identical for every `Build*` output covered by `tests/test_suite.py`; CI (`.github/workflows/ci.yml`) enforces this.

## Commands

```bash
go run main.go
go run main.go --dry-run --verbose --template-dir ./templates
go test ./...
go test ./internal/tui/...        # focused TUI check
go test ./internal/engine/...     # focused template/inference check
go test ./internal/builders/...
bash -n msingi.sh                 # required after any .sh edit
python3 tests/test_suite.py       # 3-way Bash/PS/Go parity; needs built binary + bash + pwsh
python3 scripts/check_version.py  # version string must match in all 5 files
```

Headless builder probe (no TUI):

```bash
go run main.go --test-harness --builder=<name> --project=X [--agent-id=..] [--skill-id=..]   # names: see the switch in main.go
```

`python3 tests/test_suite.py` uses `$MSINGI_BIN`, else `msingi.exe` or `msingi` in the repo root. Build it first with `go build -o msingi.exe` on Windows or `go build -o msingi` elsewhere. Binaries and `build/` are gitignored; release binaries are not committed.

## Architecture

- `main.go`: flag parsing, `go:embed templates/* agents.json skills.json`, TUI launch, `generator.Generate`.
- `internal/engine/engine.go`: `{{TOKEN}}` string substitution only. `--template-dir` overrides embedded FS for hot-reload.
- `internal/builders/`: `Build*Md` functions return file content. This is where output changes go.
- `internal/generator/generator.go`: only place that writes disk. `dry-run` skips writes.
- `internal/models/`: `LoadAgents` / `LoadSkills` parse the embedded JSON.
- `internal/tui/`: Bubble Tea wizard. Do not add generation logic here.
- `templates/*.md`: source templates with `{{TOKENS}}`.
- `agents.json` / `skills.json`: registries, `schema_version: 1.0`, kebab-case IDs ≤40 chars.

## Parity rule

Every `Build*` change must produce byte-identical output in Go, `msingi.sh`, and `msingi.ps1`. Edit Go first, mirror to both scripts, then run `python3 tests/test_suite.py`. Do not commit on red.

## Constraints

- `msingi.ps1`: CRLF line endings required. Here-string closer `"@` at column 0. No backtick escapes inside here-strings; use `$(...)`.
- `msingi.sh`: no `set -e`. Use `((i++)) || true`. Every `grep` inside `$()` needs `|| echo ""` fallback. `local` only inside functions.
- New skill: add to `skills.json` + gotcha seeds in both scripts.
- New agent: add to `agents.json`; add special-case in `Build-AgentConfig` emit loop only if non-Markdown config.
- Version strings live in `main.go` (`const version`), `msingi.sh` (`VERSION`), `msingi.ps1` (`$VERSION`), `install.ps1`. Current: `4.1.0`. Also the README badge. Bump together; `scripts/check_version.py` fails on mismatch.
- Do not alter Sprint Contract, Context Anxiety Warning, Evaluator Pattern, Kairos Trajectory, or Auto-Dream Reflection blocks without review. See `.agent/rules/research-patterns.md`.

## Read first

- `CONTRIBUTING.md`: JSON schema + Bash/PS style rules.
- `.agent/workflows/dual-script-parity.md`: pre-commit procedure.
- `.agent/rules/coding/`: Bash, JSON, sync rules.
- `docs/scaffold-spec.md`: what generated output must look like.
- `CLAUDE.md` is a pointer only; this file is canonical.
