---
name: harness-v1
description: Initialize a new repository with a docs-first harness engineering foundation for agent-first development. Use this whenever the user wants to start a new project with a short AGENTS.md, structured docs/, execution plans under docs/exec-plans, and project-specific harness-plan, harness-execute, harness-verify, and harness-reflection skills. Also use it when the user asks for harness setup, agent-first repository scaffolding, project initialization standards, or a Codex-style docs-first engineering structure.
---

# Harness V1

Install a docs-first harness foundation for a new or nearly empty project repository.

The repository itself is the record system. Keep `AGENTS.md` short and navigational. Put durable knowledge, plans, specs, and reflections in `docs/`.

## What this skill creates

Create these repository assets:

- `AGENTS.md`
- `ARCHITECTURE.md`
- `.editorconfig`
- `docs/` with indexes, design docs, product specs, references, generated docs, and execution-plan folders
- `.pre-commit-config.yaml` and `scripts/harness_lint.py` for lightweight lint and pre-commit enforcement
- `.trae/skills/harness-plan/`
- `.trae/skills/harness-execute/`
- `.trae/skills/harness-verify/`
- `.trae/skills/harness-reflection/`

Use [scaffold-spec.md](./references/scaffold-spec.md) as the source of truth for the target directory tree, required files, and starter content expectations.

Use the starter files in `templates/repository-docs/` as the default base for key root and docs entrypoints such as `README.md`, `AGENTS.md`, `ARCHITECTURE.md`, `docs/index.md`, and other knowledge-map files.

Use the starter files in `templates/repository-lint/` as the default base for:

- `docs/references/arch-rules.json`
- `scripts/harness_lint.py`
- `.pre-commit-config.yaml`

Use the starter files in `templates/repository-style/` as the default base for:

- `docs/CODE_STYLE.md`
- `docs/references/code-style-rules.json`
- `.editorconfig`
- stack-specific formatter and style-linter config files that match the detected project stack

Use the template files in `templates/project-skills/` to create the four project-local harness skills, replacing placeholders with project-specific details.

## When to use this skill

Use this skill when:

- the user is starting a new repository
- the user wants a docs-first, agent-first engineering foundation
- the user mentions harness engineering, AGENTS.md, structured docs, execution plans, or repository standards
- the user wants reusable local skills for planning, execution, verification, and reflection

Do not use this skill for large retrofits of mature repositories unless the user explicitly wants a partial adoption. This skill is optimized for new or nearly empty projects.

## Inputs to collect

Collect or infer:

- project name
- one-sentence project goal
- project type
- primary deliverables
- preferred stack
- repository state
- team size if known
- quality expectations if known

If some fields are missing, make reasonable defaults and record those assumptions in `docs/product-specs/project-brief.md`.

## Working principles

Follow these principles during installation:

1. Treat the repository as the record system.
2. Keep `AGENTS.md` compact, stable, and map-like.
3. Put durable plans in date-and-request-prefixed directories under `docs/exec-plans/`, not in chat and not in root-level ad hoc folders.
4. Prefer index files and progressive disclosure over giant instruction files.
5. Generate project-local skills whose resources live with the skill itself.
6. Keep starter docs concise but useful enough to anchor future work.

## Installation workflow

### 1. Inspect the repository

- Confirm the target repository path.
- Check whether the repository is empty or nearly empty.
- Preserve any existing user-authored root files unless replacement is clearly intended.

### 2. Build the project profile

- Turn the user input into a concise project profile.
- Infer missing values conservatively.
- Use that profile to customize generated docs and child skills.
- Detect the dominant stack and choose the best matching style-tool templates.

### 3. Create the docs-first scaffold

Create the directory tree and files described in [scaffold-spec.md](./references/scaffold-spec.md).

When writing starter docs:

- keep each file short
- prefer bullet-driven structure
- include pointers to deeper docs
- avoid pretending unknown details are settled facts

### 4. Create project-local harness skills

Create these directories:

- `.trae/skills/harness-plan/`
- `.trae/skills/harness-execute/`
- `.trae/skills/harness-verify/`
- `.trae/skills/harness-reflection/`

Use the corresponding files under `templates/project-skills/` as the base. Replace placeholders such as:

- `{{PROJECT_NAME}}`
- `{{PROJECT_GOAL}}`
- `{{PROJECT_TYPE}}`
- `{{STACK_SUMMARY}}`

Make the descriptions specific enough that the local skills trigger when the user asks to plan work, execute a plan, verify completion, or reflect after completion.

### 5. Finalize the initial knowledge map

Ensure:

- `AGENTS.md` points into `docs/index.md` and `ARCHITECTURE.md`
- `docs/index.md` points to the major knowledge domains
- `docs/exec-plans/index.md` explains the `<date>-<req-no>-<slug>/plan.md` → `verify.md` → `reflection.md` lifecycle
- `docs/PLANS.md` describes date-and-request-prefixed directory naming and archive movement

## Output expectations

After installation, provide:

- a concise summary of created assets
- assumptions that were filled in automatically
- the recommended first next step, usually to use `harness-plan`

## Quality bar

The installation is only complete if:

- `AGENTS.md` is short and navigational
- `docs/` exists and contains the required index structure
- `docs/exec-plans/active/` and `docs/exec-plans/completed/` exist
- exec-plan work is organized by date-and-request-prefixed directories instead of flat files
- the four project-local harness skills exist
- the child skill templates reference `docs/` as the record system

## Reference files

- [scaffold-spec.md](./references/scaffold-spec.md) — final scaffold structure and starter-content rules
- `templates/project-skills/harness-plan/SKILL.md`
- `templates/project-skills/harness-execute/SKILL.md`
- `templates/project-skills/harness-verify/SKILL.md`
- `templates/project-skills/harness-reflection/SKILL.md`
