# Plans

Execution plans are first-class artifacts in this repository.

## Locations
- Active plan sets live in `exec-plans/active/<date>-<req-no>-<slug>/`
- Each active plan directory keeps `plan.md` and `verify.md`
- Completed plan sets live in `exec-plans/completed/<date>-<req-no>-<slug>/`
- Verification closes the loop by moving a passing plan set into `completed/`

## Naming
- Use one stable `<date>-<req-no>-<slug>/` directory per plan set
- Use the same date-plus-request prefix across active and completed states
- Use `plan.md` for the plan file
- Use `verify.md` for the verification report
- Keep lessons learned, follow-up actions, and residual debt notes inside the final `verify.md`
