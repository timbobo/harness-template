# Code Style

## Goal
- Keep code readable, predictable, and easy for both humans and agents to modify.

## Source Of Truth
- `docs/references/code-style-rules.json` is the machine-readable style policy.
- Stack-specific formatter and linter config files are the execution layer.
- When tool behavior and prose differ, prefer the tool configuration, then update docs to match.

## Principles
- Prefer clarity over cleverness.
- Keep files focused and reasonably small.
- Prefer explicit naming over abbreviations.
- Use shared logging interfaces instead of ad hoc prints.
- Keep comments minimal and use docs to explain architectural why.

## Enforcement
- Run `python3 scripts/harness_lint.py lint` for repository-level checks.
- Use stack-native formatters and linters where available.
- Pre-commit should block style regressions before code reaches CI.

## Stack Guidance
- Node and TypeScript: Prettier + ESLint
- Python: Ruff format + Ruff check
- Go: gofmt + golangci-lint
- Rust: cargo fmt + cargo clippy
- JVM: .editorconfig + recommended spotless or ktlint/checkstyle setup
- .NET: .editorconfig + dotnet format
