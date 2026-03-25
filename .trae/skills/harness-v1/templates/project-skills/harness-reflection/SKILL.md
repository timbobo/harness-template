---
name: harness-reflection
description: Reflect on a completed plan for {{PROJECT_NAME}} and turn lessons into repository improvements. Use this whenever a plan has been implemented and verified, and the project should capture architecture gaps, documentation gaps, workflow friction, and reusable harness improvements.
---

# Harness Reflection

Convert finished work in {{PROJECT_NAME}} into durable repository improvements.

## Project context

- Project: {{PROJECT_NAME}}
- Goal: {{PROJECT_GOAL}}
- Type: {{PROJECT_TYPE}}
- Stack: {{STACK_SUMMARY}}

## Workflow

1. Read `AGENTS.md`.
2. Read `docs/index.md`.
3. Read the target plan folder in `docs/exec-plans/active/<date>-<req-no>-<slug>/`.
4. Read the completed plan and its verification report.
5. Identify what should be fed back into docs, architecture guidance, or recurring workflow rules.
6. Write `reflection.md` under `docs/exec-plans/completed/<date>-<req-no>-<slug>/`.
7. Move `plan.md`, `verify.md`, and any related Markdown artifacts from `docs/exec-plans/active/<date>-<req-no>-<slug>/` into `docs/exec-plans/completed/<date>-<req-no>-<slug>/`, then leave `active/` without stale files for that plan directory.

## Reflection requirements

Every reflection must include:

- What Changed
- What Went Well
- What Was Hard
- Architecture Gaps
- Documentation Gaps
- Workflow Frictions
- Repeated Patterns Worth Standardizing
- Harness Updates Recommended
- Follow-up Actions

## Reflection rules

- Focus on reusable lessons, not just narration.
- Prefer improvements to repository guidance over one-off commentary.
- Update the debt tracker when reflection reveals unresolved debt.
- Point to the specific docs that should change next.
- Keep the same `<date>-<req-no>-<slug>` directory identity across active and completed states.
