# Plans

Execution plans are first-class artifacts in this repository.

## Locations
- Active plan sets live in `exec-plans/active/<date>-<req-no>-<slug>/`
- Each active plan directory keeps `plan.md` and `verify.md`
- Completed plan sets live in `exec-plans/completed/<date>-<req-no>-<slug>/`
- Reflection closes the loop by moving the plan set into `completed/` and adding `reflection.md`

## Naming
- Use one stable `<date>-<req-no>-<slug>/` directory per plan set
- Use the same date-plus-request prefix across active and completed states
- Use `plan.md` for the plan file
- Use `verify.md` for the verification report
- Use `reflection.md` for the final reflection
