---
name: harness-execute
description: Execute an approved harness plan for {{PROJECT_NAME}}. Use this whenever there is an active plan under docs/exec-plans/active and the work should be implemented step by step while preserving architecture boundaries, honoring planned technical decisions, protecting extension points, and recording meaningful deviations with verification evidence.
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
3. Read `checklists/execute-checklist.md` and `references/execution-rules.md`.
4. Read the target plan in `docs/exec-plans/active/<date>-<req-no>-<slug>/plan.md`, including technical decisions, stable contracts, extension points, and exit criteria.
5. Implement the work in small, coherent steps.
6. Keep the plan file current with execution status, produced evidence, and any meaningful deviation from the original plan.
7. Update impacted docs when the implementation changes repository truth.

## Execution rules

- Do not silently expand scope.
- Keep code changes aligned with documented boundaries.
- Preserve the plan’s technical decisions unless the plan is explicitly updated with a justified deviation.
- Protect stable contracts and extension points so future work can extend behavior without rewriting core flows.
- Treat plan steps, docs updates, and verification readiness as part of the implementation.
- Keep execution status, deviations, evidence produced, and contract impact legible in the active plan.
- If implementation reveals a design gap, update the relevant docs or note the gap explicitly.
- End with a concise execution summary suitable for the next verification pass.
