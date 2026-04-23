# Verification Rules

- Verification is independent from implementation.
- Exit criteria from the plan are the primary contract.
- Technical decisions, stable contracts, and extension points from the plan are part of that contract.
- Verification should map each exit criterion to concrete evidence or a clear failure.
- Simplification during verification must preserve exact behavior.
- Keep simplification scoped to recently modified or verification-relevant code.
- Prefer explicit clarity and maintainability over clever rewrites.
- Documentation sync is a required check, not a nice-to-have.
- If work passes, capture reusable lessons, follow-up actions, and newly opened debt in `verify.md` before archiving the plan set to `completed/`.
- If work is incomplete, fail clearly, say what remains, and keep the plan set in `active/`.
