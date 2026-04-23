name: harness-verify
description: Verify whether planned work for {{PROJECT_NAME}} is actually complete. Use this whenever implementation claims to be done and the work needs an independent pass over exit criteria, planned technical decisions, extensibility safeguards, build or test evidence, docs synchronization, residual risk, and final closeout before the plan set moves into `completed/`.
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
3. Read `checklists/verify-checklist.md` and `references/verification-rules.md`.
4. Read the relevant active plan set from `docs/exec-plans/active/<date>-<req-no>-<slug>/`, including technical decisions, stable contracts, extension points, execution status, and evidence matrix.
5. Verify the work against the plan’s exit criteria and recorded evidence.
6. Run a focused simplification pass on recently modified code while preserving exact functionality.
7. Re-check the relevant build, test, or equivalent verification evidence if the simplification pass changed code.
8. Write a report to `docs/exec-plans/active/<date>-<req-no>-<slug>/verify.md`.
9. If the final verdict passes, capture reusable lessons and follow-up actions in `verify.md`, then move `plan.md` and `verify.md` into `docs/exec-plans/completed/<date>-<req-no>-<slug>/`.
10. If the final verdict fails, leave the plan set in `active/` and make the next required action explicit.

## Verification report requirements

Every verification report must include:

- Verification Scope
- Exit Criteria Coverage
- Checks Performed
- Evidence Reviewed
- Results Summary
- Code Simplification Check
- Passes
- Failures
- Documentation Sync Check
- Lessons Worth Keeping
- Debt Or Gaps Opened
- Follow-up Actions
- Residual Risks
- Final Verdict
- Recommended Next Action

## Verification rules

- Do not trust implementation claims without evidence.
- Check whether the implementation preserved the planned technical decisions, stable contracts, and extension points.
- Check docs synchronization explicitly.
- Use the plan’s own exit criteria as the primary contract.
- Make the verification report easy to audit by mapping each exit criterion to evidence or failure.
- If you simplify code during verification, preserve exact behavior and stay within recently modified or verification-relevant scope.
- Prefer clearer, more explicit code over dense or clever rewrites when simplifying.
- If the work passes, use `verify.md` to record reusable lessons, remaining debt, and follow-up actions before archiving to `completed/`.
- If the work is incomplete, say so directly, identify the next required action, and keep the plan set in `active/`.
