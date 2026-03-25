# JVM Style Setup

- Prefer `.editorconfig` as the baseline shared formatting contract.
- Prefer `spotless` for formatting orchestration.
- Prefer `ktlint` for Kotlin style or `checkstyle` for Java style, depending on the codebase.
- Use ArchUnit for architecture-level boundaries rather than trying to encode all structure in style tools.
