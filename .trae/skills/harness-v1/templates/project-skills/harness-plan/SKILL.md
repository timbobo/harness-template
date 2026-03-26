---
name: harness-plan
description: Create a repository-grounded implementation plan for {{PROJECT_NAME}}. Use this whenever the user proposes a new feature, refactor, bug fix, milestone, or architectural change and the work should first be turned into a structured plan with scope, technical decisions, extensibility considerations, validation strategy, and explicit exit criteria.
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
3. Read `checklists/plan-checklist.md`, `references/planning-rules.md`, and `templates/plan-template.md`.
4. Read the most relevant docs in `docs/design-docs/`, `docs/product-specs/`, and top-level `docs/*.md`.
5. Identify the affected architecture areas, knowledge gaps, and decisions that should stay stable after implementation.
6. Create or reuse `docs/exec-plans/active/<date>-<req-no>-<slug>/`.
7. Write a structured plan to `docs/exec-plans/active/<date>-<req-no>-<slug>/plan.md`.

## Plan requirements

Every plan must include:

- Background
- Goal
- Non-goals
- Scope
- Affected Areas
- Architecture Touchpoints
- Technical Decisions
- Stable Contracts
- Extension Points
- Change Constraints
- Execution Steps
- Verification Strategy
- Evidence Matrix
- Documentation Updates
- Risks and Unknowns
- Exit Criteria
- Execution Status
- Deviations
- Evidence Produced
- Contract Impact
- Execution Summary

## Planning rules

- Treat `docs/` as the source of truth.
- Keep the plan specific enough to execute, not just discuss.
- Make technical decisions explicit when they meaningfully affect architecture, delivery, or verification.
- For important technical choices, record alternatives considered, decision rationale, extensibility impact, and verification implications.
- Define the stable contracts and extension points so implementation can add behavior without rewriting core flows.
- Use stable IDs for execution steps, exit criteria, and evidence references when the work is non-trivial.
- Leave clear sections in the active plan for execution tracking so implementation and verification can share one repository-grounded record.
- Include docs updates as first-class work.
- Prefer one stable `<date>-<req-no>-<slug>` directory per plan set, with simple filenames inside it.
- If knowledge is missing, record the gap instead of guessing.
