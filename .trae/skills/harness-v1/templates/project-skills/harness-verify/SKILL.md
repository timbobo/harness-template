---
name: harness-verify
description: Verify whether planned work for {{PROJECT_NAME}} is actually complete. Use this whenever implementation claims to be done and the work needs an independent pass over exit criteria, focused code simplification, build or test evidence, docs synchronization, and residual risk.
---

# Harness Verify

Run an independent verification pass for {{PROJECT_NAME}}.

## Project context

- Project: {{PROJECT_NAME}}
- Goal: {{PROJECT_GOAL}}
- Type: {{PROJECT_TYPE}}
- Stack: {{STACK_SUMMARY}}

## Workflow

1. Read `AGENTS.md`.
2. Read `docs/index.md`.
3. Read the relevant active plan set from `docs/exec-plans/active/<date>-<req-no>-<slug>/`.
4. Verify the work against the plan’s exit criteria.
5. Run a focused simplification pass on recently modified code while preserving exact functionality.
6. Re-check the relevant build, test, or equivalent verification evidence if the simplification pass changed code.
7. Write a report to `docs/exec-plans/active/<date>-<req-no>-<slug>/verify.md`.

## Verification report requirements

Every verification report must include:

- Verification Scope
- Checks Performed
- Results Summary
- Code Simplification Check
- Passes
- Failures
- Documentation Sync Check
- Residual Risks
- Final Verdict
- Recommended Next Action

## Verification rules

- Do not trust implementation claims without evidence.
- Check docs synchronization explicitly.
- Use the plan’s own exit criteria as the primary contract.
- If you simplify code during verification, preserve exact behavior and stay within recently modified or verification-relevant scope.
- Prefer clearer, more explicit code over dense or clever rewrites when simplifying.
- If the work is incomplete, say so directly and identify the next required action.
