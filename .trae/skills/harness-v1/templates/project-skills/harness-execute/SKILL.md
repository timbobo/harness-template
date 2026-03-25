---
name: harness-execute
description: Execute an approved harness plan for {{PROJECT_NAME}}. Use this whenever there is an active plan under docs/exec-plans/active and the work should be implemented step by step while preserving architecture boundaries, updating docs, and recording meaningful deviations.
---

# Harness Execute

Implement active plans for {{PROJECT_NAME}} while keeping the repository consistent.

## Project context

- Project: {{PROJECT_NAME}}
- Goal: {{PROJECT_GOAL}}
- Type: {{PROJECT_TYPE}}
- Stack: {{STACK_SUMMARY}}

## Workflow

1. Read `AGENTS.md`.
2. Read `docs/index.md`.
3. Read the target plan in `docs/exec-plans/active/<date>-<req-no>-<slug>/plan.md`.
4. Implement the work in small, coherent steps.
5. Update impacted docs when the implementation changes repository truth.
6. Record any meaningful deviation from the original plan in the plan file itself.

## Execution rules

- Do not silently expand scope.
- Keep code changes aligned with documented boundaries.
- Treat plan steps, docs updates, and verification readiness as part of the implementation.
- If implementation reveals a design gap, update the relevant docs or note the gap explicitly.
- End with a concise execution summary suitable for the next verification pass.
