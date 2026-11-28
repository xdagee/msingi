# AGENTS.md

Go is canonical. `msingi.sh` is a lightweight stub. `msingi.ps1` is legacy reference. Keep all three in parity.

## Commands

```bash
go run main.go
go run main.go --dry-run --verbose --template-dir ./templates
go test ./...
go test ./internal/tui/...        # focused TUI check
go test ./internal/engine/...     # focused template/inference check
go test ./internal/builders/...
bash -n msingi.sh                 # required after any .sh edit
python3 tests/test_suite.py       # 3-way Bash/PS/Go parity; needs built msingi.exe + bash + pwsh
```

Headless builder probe (no TUI):

```bash
go run main.go --test-harness --builder=<plans|plan_template|inbox|quality|observability|context|tasks|workstreams|trajectory|agent|agent_config|skill_spec|skill_gotchas|skill_eval> --project=X [--agent-id=..] [--skill-id=..]
```

`python3 tests/test_suite.py` expects `msingi.exe` in repo root. Build it first with `go build -o msingi.exe` on Windows or `go build -o msingi` elsewhere.

## Architecture

- `main.go`: flag parsing, `go:embed templates/* agents.json skills.json`, TUI launch, `generator.Generate`.
- `internal/engine/engine.go`: `{{TOKEN}}` string substitution only. `--template-dir` overrides embedded FS for hot-reload.
- `internal/builders/`: `Build*Md` functions return file content. This is where output changes go.
- `internal/generator/generator.go`: only place that writes disk. `dry-run` skips writes.
- `internal/models/`: `LoadAgents` / `LoadSkills` parse the embedded JSON.
- `internal/tui/`: Bubble Tea wizard. Do not add generation logic here.
- `templates/*.md`: 14 source templates with `{{TOKENS}}`.
- `agents.json` / `skills.json`: registries, `schema_version: 1.0`, kebab-case IDs ≤40 chars.

## Parity rule

Every `Build*` change must produce byte-identical output in Go, `msingi.sh`, and `msingi.ps1`. Edit Go first, mirror to both scripts, then run `python3 tests/test_suite.py`. Do not commit on red.

## Constraints

- `msingi.ps1`: CRLF line endings required. Here-string closer `"@` at column 0. No backtick escapes inside here-strings; use `$(...)`.
- `msingi.sh`: no `set -e`. Use `((i++)) || true`. Every `grep` inside `$()` needs `|| echo ""` fallback. `local` only inside functions.
- New skill: add to `skills.json` + gotcha seeds in both scripts.
- New agent: add to `agents.json`; add special-case in `Build-AgentConfig` emit loop only if non-Markdown config.
- Version strings live in `main.go` (`const version`), `msingi.sh` (`VERSION`), `msingi.ps1` (`$VERSION`), `install.ps1`. Current: `4.1.0`. Bump together.
- Do not alter Sprint Contract, Context Anxiety Warning, Evaluator Pattern, Kairos Trajectory, or Auto-Dream Reflection blocks without review. See `.agent/rules/research-patterns.md`.

## Read first

- `CONTRIBUTING.md`: JSON schema + Bash/PS style rules.
- `.agent/workflows/dual-script-parity.md`: pre-commit procedure.
- `.agent/rules/coding/`: Bash, JSON, sync rules.
- `docs/scaffold-spec.md`: what generated output must look like.
- `CLAUDE.md` is a pointer only; this file is canonical.
