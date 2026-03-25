---
name: harness-plan
description: Create a repository-grounded implementation plan for {{PROJECT_NAME}}. Use this whenever the user proposes a new feature, refactor, bug fix, milestone, or architectural change and the work should first be turned into a structured plan with scope, affected docs, validation strategy, and explicit exit criteria.
---

# Harness Plan

Create plans for {{PROJECT_NAME}} using the repository itself as the record system.

## Project context

- Project: {{PROJECT_NAME}}
- Goal: {{PROJECT_GOAL}}
- Type: {{PROJECT_TYPE}}
- Stack: {{STACK_SUMMARY}}

## Workflow

1. Read `AGENTS.md`.
2. Read `docs/index.md`.
3. Read the most relevant docs in `docs/design-docs/`, `docs/product-specs/`, and top-level `docs/*.md`.
4. Identify the affected architecture areas and knowledge gaps.
5. Create or reuse `docs/exec-plans/active/<date>-<req-no>-<slug>/`.
6. Write a structured plan to `docs/exec-plans/active/<date>-<req-no>-<slug>/plan.md`.

## Plan requirements

Every plan must include:

- Background
- Goal
- Non-goals
- Scope
- Affected Areas
- Architecture Touchpoints
- Execution Steps
- Verification Strategy
- Documentation Updates
- Risks and Unknowns
- Exit Criteria

## Planning rules

- Treat `docs/` as the source of truth.
- Keep the plan specific enough to execute, not just discuss.
- Include docs updates as first-class work.
- Prefer one stable `<date>-<req-no>-<slug>` directory per plan set, with simple filenames inside it.
- If knowledge is missing, record the gap instead of guessing.
