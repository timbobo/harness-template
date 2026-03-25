# Harness V1 Scaffold Spec

This file defines the repository layout that `harness-v1` installs for a new project.

## Directory tree

```text
<project-root>/
├── README.md
├── AGENTS.md
├── ARCHITECTURE.md
├── docs/
│   ├── index.md
│   ├── DESIGN.md
│   ├── FRONTEND.md
│   ├── PLANS.md
│   ├── PRODUCT_SENSE.md
│   ├── QUALITY_SCORE.md
│   ├── RELIABILITY.md
│   ├── SECURITY.md
│   ├── design-docs/
│   │   ├── index.md
│   │   ├── core-beliefs.md
│   │   ├── architecture-layering.md
│   │   └── doc-status.md
│   ├── exec-plans/
│   │   ├── index.md
│   │   ├── active/
│   │   ├── completed/
│   │   └── tech-debt-tracker.md
│   ├── product-specs/
│   │   ├── index.md
│   │   ├── project-brief.md
│   │   ├── scope.md
│   │   └── roadmap.md
│   ├── references/
│   │   ├── index.md
│   │   └── stack-notes.md
│   └── generated/
│       └── index.md
└── .trae/
    └── skills/
        ├── harness-plan/
        ├── harness-execute/
        ├── harness-verify/
        └── harness-reflection/
```

## Root file rules

### README.md

Keep it human-oriented and concise. Include:

- project name
- one-sentence goal
- current status
- high-level stack
- where to start reading next

### AGENTS.md

Keep it short, roughly 80-150 lines. Treat it as a map, not an encyclopedia.

Include:

- mission
- repository map
- source-of-truth pointers
- workflow summary
- architecture entry points
- verification expectations

### ARCHITECTURE.md

Keep it as a top-level architecture map. It should point readers into:

- `docs/design-docs/`
- `docs/FRONTEND.md`
- `docs/RELIABILITY.md`
- `docs/SECURITY.md`

## docs/ top-level file rules

### docs/index.md

This is the knowledge-base homepage. It should:

- describe the main document domains
- point to the best starting docs
- mention active planning location
- explain that the repository is the record system

### docs/DESIGN.md

Describe high-level design principles and experience goals.

### docs/FRONTEND.md

Describe UI structure, frontend boundaries, or mark it as pending if the project is not frontend-heavy.

### docs/PLANS.md

Explain:

- why plans are first-class artifacts
- naming guidance
- where active and completed plans live
- how verify and reflection files relate to plans

### docs/PRODUCT_SENSE.md

Describe the intended user value and decision criteria for prioritization.

### docs/QUALITY_SCORE.md

Describe what “good enough” means for the project, including quality dimensions.

### docs/RELIABILITY.md

Describe reliability expectations, failure handling, and stability concerns.

### docs/SECURITY.md

Describe security principles, secrets handling, and boundary protections.

## design-docs rules

### docs/design-docs/index.md

List the key design docs and what each one answers.

### docs/design-docs/core-beliefs.md

Capture the project’s core engineering beliefs and agent-first operating assumptions.

### docs/design-docs/architecture-layering.md

Describe system boundaries, layers, and dependency direction at a starter level.

### docs/design-docs/doc-status.md

Track which important documents exist, which are partial, and which need future expansion.

## exec-plans rules

### docs/exec-plans/index.md

Explain the lifecycle of plans:

- plans begin in `active/`
- verification artifacts stay alongside active plans
- reflections and finalized work move into `completed/`

### docs/exec-plans/active/

Store active plan files here, using names like:

- `YYYY-MM-DD-feature-name.md`
- `YYYY-MM-DD-feature-name-verify.md`

### docs/exec-plans/completed/

Store reflection and archived plan artifacts here, using names like:

- `YYYY-MM-DD-feature-name-reflection.md`

### docs/exec-plans/tech-debt-tracker.md

Keep a short running list of known debt, architectural rough edges, and future cleanup items.

## product-specs rules

### docs/product-specs/index.md

List the core product specification docs and their intent.

### docs/product-specs/project-brief.md

Include:

- what the project is
- who it is for
- what is being delivered
- known assumptions
- current stack summary

### docs/product-specs/scope.md

Describe in-scope, out-of-scope, and current delivery boundaries.

### docs/product-specs/roadmap.md

Describe near-term direction and milestone themes rather than fake precision.

## references rules

### docs/references/index.md

Explain what reference docs exist and when to read them.

### docs/references/stack-notes.md

Summarize stack conventions, important third-party notes, and implementation constraints.

## generated rules

### docs/generated/index.md

Reserve this area for generated documentation and note that files here may be machine-refreshed.

## Writing rules for all starter docs

- Keep content compact and scannable.
- Prefer bullets and short sections over long prose.
- Mark unknowns clearly instead of inventing details.
- Use links between docs whenever appropriate.
- Make each file useful enough to guide future work, but not bloated.
