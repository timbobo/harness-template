import argparse
import fnmatch
import json
import os
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Any


@dataclass(frozen=True)
class Issue:
    severity: str
    code: str
    message: str
    fixes: list[str]
    docs: list[str]
    file: str | None = None
    line: int | None = None

    def to_dict(self) -> dict[str, Any]:
        return {
            "severity": self.severity,
            "code": self.code,
            "message": self.message,
            "fixes": self.fixes,
            "docs": self.docs,
            "file": self.file,
            "line": self.line,
        }


def load_arch_rules(repo_root: Path) -> dict[str, Any]:
    path = repo_root / "docs" / "references" / "arch-rules.json"
    if not path.exists():
        raise FileNotFoundError(str(path))
    return json.loads(path.read_text(encoding="utf-8"))


def load_style_rules(repo_root: Path) -> dict[str, Any]:
    path = repo_root / "docs" / "references" / "code-style-rules.json"
    if not path.exists():
        raise FileNotFoundError(str(path))
    return json.loads(path.read_text(encoding="utf-8"))


def posix_relpath(path: Path, root: Path) -> str:
    return path.relative_to(root).as_posix()


def should_ignore(rel_posix: str, ignore_globs: list[str]) -> bool:
    for pat in ignore_globs:
        if fnmatch.fnmatch(rel_posix, pat):
            return True
    return False


def read_lines(path: Path) -> list[str]:
    return path.read_text(encoding="utf-8", errors="replace").splitlines()


def detect_stack(repo_root: Path) -> list[str]:
    stacks: list[str] = []
    if (repo_root / "package.json").exists():
        stacks.append("node")
    if (repo_root / "pyproject.toml").exists() or (repo_root / "requirements.txt").exists():
        stacks.append("python")
    if (repo_root / "go.mod").exists():
        stacks.append("go")
    if (repo_root / "Cargo.toml").exists():
        stacks.append("rust")
    if (repo_root / "pom.xml").exists() or (repo_root / "build.gradle").exists() or (repo_root / "build.gradle.kts").exists():
        stacks.append("jvm")
    if any(repo_root.glob("*.sln")) or any(repo_root.rglob("*.csproj")):
        stacks.append("dotnet")
    return stacks


def lint_docs_structure(repo_root: Path) -> list[Issue]:
    required = [
        repo_root / "AGENTS.md",
        repo_root / "ARCHITECTURE.md",
        repo_root / ".editorconfig",
        repo_root / ".pre-commit-config.yaml",
        repo_root / "docs" / "index.md",
        repo_root / "docs" / "CODE_STYLE.md",
        repo_root / "docs" / "PLANS.md",
        repo_root / "docs" / "exec-plans" / "index.md",
        repo_root / "docs" / "exec-plans" / "active",
        repo_root / "docs" / "exec-plans" / "completed",
        repo_root / "docs" / "product-specs" / "project-brief.md",
        repo_root / "docs" / "references" / "stack-notes.md",
        repo_root / "docs" / "references" / "arch-rules.json",
        repo_root / "docs" / "references" / "code-style-rules.json",
    ]
    issues: list[Issue] = []
    for path in required:
        if path.exists():
            continue
        issues.append(
            Issue(
                severity="error",
                code="DOCS_MISSING",
                message=f"缺少必需的仓库文件或目录: {posix_relpath(path, repo_root)}",
                fixes=[
                    "补齐 docs-first 结构并确保文件进入 docs/ 记录系统。",
                    "优先创建 docs/index.md 与 docs/exec-plans/index.md，保证智能体有地图入口。",
                ],
                docs=[
                    "docs/index.md",
                    "docs/PLANS.md",
                    "docs/design-docs/doc-status.md",
                    "docs/CODE_STYLE.md",
                ],
            )
        )
    return issues


def lint_agents_md_size(repo_root: Path, max_lines: int) -> list[Issue]:
    path = repo_root / "AGENTS.md"
    if not path.exists():
        return []
    lines = read_lines(path)
    if len(lines) <= max_lines:
        return []
    return [
        Issue(
            severity="error",
            code="AGENTS_TOO_LONG",
            message=f"AGENTS.md 过长: {len(lines)} 行，超过上限 {max_lines} 行。",
            fixes=[
                "将详细规则与长文本迁移到 docs/ 中的对应文件。",
                "保留 AGENTS.md 为导航目录，指向 docs/index.md、ARCHITECTURE.md 等入口。",
            ],
            docs=[
                "docs/index.md",
                "docs/PLANS.md",
            ],
            file="AGENTS.md",
        )
    ]


PLAN_DIR_RE = re.compile(r"^\d{4}-\d{2}-\d{2}-\d{3}-[a-z0-9][a-z0-9-]*$")
ACTIVE_PLAN_FILES = {"plan.md", "verify.md"}
COMPLETED_PLAN_FILES = {"plan.md", "verify.md", "reflection.md"}


def lint_plan_bucket(
    repo_root: Path,
    bucket: Path,
    bucket_name: str,
    allowed_files: set[str],
    required_files: set[str],
) -> list[Issue]:
    issues: list[Issue] = []
    if not bucket.exists():
        return issues
    for entry in bucket.iterdir():
        if entry.is_file() and entry.suffix == ".md":
            issues.append(
                Issue(
                    severity="error",
                    code="PLAN_BAD_NAME",
                    message=f"{bucket_name} 目录下不应直接放置 Markdown 文件: {entry.name}",
                    fixes=[
                        "将该文件移动到对应的 <date>-<req-no>-<slug>/ 目录中。",
                        f"确保 {bucket_name} 目录只包含按日期、需求序号和 slug 命名的子目录。",
                    ],
                    docs=[
                        "docs/PLANS.md",
                        "docs/exec-plans/index.md",
                    ],
                    file=posix_relpath(entry, repo_root),
                )
            )
            continue
        if not entry.is_dir():
            continue
        if not PLAN_DIR_RE.match(entry.name):
            issues.append(
                Issue(
                    severity="error",
                    code="PLAN_BAD_NAME",
                    message=f"{bucket_name} 目录下计划目录名不符合约定: {entry.name}",
                    fixes=[
                        "将目录重命名为 YYYY-MM-DD-NNN-<slug> 形式。",
                        "为同一计划集保持稳定的日期、需求序号和 slug 组合。",
                    ],
                    docs=[
                        "docs/PLANS.md",
                        "docs/exec-plans/index.md",
                    ],
                    file=posix_relpath(entry, repo_root),
                )
            )
        markdown_files = {child.name for child in entry.iterdir() if child.is_file() and child.suffix == ".md"}
        unexpected_files = sorted(markdown_files - allowed_files)
        for file_name in unexpected_files:
            issues.append(
                Issue(
                    severity="error",
                    code="PLAN_BAD_NAME",
                    message=f"{bucket_name}/{entry.name} 包含不符合约定的文件: {file_name}",
                    fixes=[
                        f"只保留 {', '.join(sorted(allowed_files))} 这些标准文件名。",
                        "将额外说明迁移到其他 docs 位置，或使用标准文件名承载内容。",
                    ],
                    docs=[
                        "docs/PLANS.md",
                        "docs/exec-plans/index.md",
                    ],
                    file=posix_relpath(entry / file_name, repo_root),
                )
            )
        missing_files = sorted(required_files - markdown_files)
        for file_name in missing_files:
            issues.append(
                Issue(
                    severity="error",
                    code="PLAN_MISSING_FILE",
                    message=f"{bucket_name}/{entry.name} 缺少必需文件: {file_name}",
                    fixes=[
                        f"补齐 {file_name}。",
                        "确保计划生命周期文件按计划目录完整归档。",
                    ],
                    docs=[
                        "docs/PLANS.md",
                        "docs/exec-plans/index.md",
                    ],
                    file=posix_relpath(entry, repo_root),
                )
            )
    return issues


def lint_plan_naming(repo_root: Path) -> list[Issue]:
    active = repo_root / "docs" / "exec-plans" / "active"
    completed = repo_root / "docs" / "exec-plans" / "completed"
    issues = lint_plan_bucket(repo_root, active, "active", ACTIVE_PLAN_FILES, {"plan.md"})
    issues.extend(
        lint_plan_bucket(
            repo_root,
            completed,
            "completed",
            COMPLETED_PLAN_FILES,
            {"plan.md", "reflection.md"},
        )
    )
    return issues


def module_for_path(rel_posix: str, modules: list[dict[str, Any]]) -> str | None:
    for m in modules:
        for g in m.get("path_globs", []):
            if fnmatch.fnmatch(rel_posix, g):
                return m.get("name")
    return None


def extract_imports(text: str, language: str) -> list[str]:
    imports: list[str] = []
    if language in ("js", "ts"):
        for m in re.finditer(r"import\\s+[^;]*?\\s+from\\s+['\\\"]([^'\\\"]+)['\\\"]", text):
            imports.append(m.group(1))
        for m in re.finditer(r"require\\(\\s*['\\\"]([^'\\\"]+)['\\\"]\\s*\\)", text):
            imports.append(m.group(1))
    elif language == "py":
        for m in re.finditer(r"^\\s*import\\s+([a-zA-Z0-9_\\.]+)", text, flags=re.MULTILINE):
            imports.append(m.group(1))
        for m in re.finditer(r"^\\s*from\\s+([a-zA-Z0-9_\\.]+)\\s+import\\s+", text, flags=re.MULTILINE):
            imports.append(m.group(1))
    elif language == "go":
        for m in re.finditer(r"^\\s*import\\s+\\\"([^\\\"]+)\\\"", text, flags=re.MULTILINE):
            imports.append(m.group(1))
        block = re.search(r"import\\s*\\((.*?)\\)", text, flags=re.DOTALL)
        if block:
            for m in re.finditer(r"\\\"([^\\\"]+)\\\"", block.group(1)):
                imports.append(m.group(1))
    elif language in ("java", "kt"):
        for m in re.finditer(r"^\\s*import\\s+([a-zA-Z0-9_\\.]+)", text, flags=re.MULTILINE):
            imports.append(m.group(1))
    elif language == "rs":
        for m in re.finditer(r"^\\s*use\\s+([a-zA-Z0-9_:\\-]+)", text, flags=re.MULTILINE):
            imports.append(m.group(1))
    return imports


def guess_language(path: Path) -> str | None:
    suffix = path.suffix.lower()
    if suffix in (".ts", ".tsx"):
        return "ts"
    if suffix in (".js", ".jsx", ".mjs", ".cjs"):
        return "js"
    if suffix == ".py":
        return "py"
    if suffix == ".go":
        return "go"
    if suffix in (".java",):
        return "java"
    if suffix in (".kt", ".kts"):
        return "kt"
    if suffix == ".rs":
        return "rs"
    return None


def resolve_relative_import(from_file: Path, import_path: str) -> Path | None:
    if not import_path.startswith("."):
        return None
    base = from_file.parent
    candidates: list[Path] = []
    p = (base / import_path).resolve()
    candidates.append(p)
    exts = [".ts", ".tsx", ".js", ".jsx", ".mjs", ".cjs", ".py", ".go", ".java", ".kt", ".kts", ".rs"]
    for ext in exts:
        candidates.append(Path(str(p) + ext))
    for ext in exts:
        candidates.append(p / ("index" + ext))
    for c in candidates:
        if c.exists() and c.is_file():
            return c
    return None


def iter_scannable_files(repo_root: Path, source_roots: list[str], ignore_globs: list[str]) -> list[Path]:
    files: list[Path] = []
    for root_name in source_roots:
        root_path = repo_root / root_name
        if not root_path.exists():
            continue
        for p in root_path.rglob("*"):
            if not p.is_file():
                continue
            rel = posix_relpath(p, repo_root)
            if should_ignore(rel, ignore_globs):
                continue
            files.append(p)
    return files


def recommended_stack_rules(stack: list[str]) -> tuple[list[str], list[str]]:
    fixes: list[str] = []
    docs: list[str] = ["docs/references/arch-rules.json", "docs/design-docs/architecture-layering.md"]
    if "node" in stack:
        fixes.append("可选增强: 安装并配置 ESLint + 边界规则插件，作为架构约束的更强执行层。")
        fixes.append("可选增强: 引入 dependency-cruiser 或类似工具做依赖图/循环检测。")
    if "python" in stack:
        fixes.append("可选增强: 使用 ruff 负责代码质量，再用 import-linter 负责跨模块依赖契约。")
    if "go" in stack:
        fixes.append("可选增强: 使用 golangci-lint 或 depguard 类工具做包依赖白名单/黑名单。")
    if "rust" in stack:
        fixes.append("可选增强: 使用 cargo clippy 与 workspace 依赖约束配合执行。")
    if "jvm" in stack:
        fixes.append("可选增强: 使用 ArchUnit 将分层/分包约束固化为测试。")
    if not fixes:
        fixes.append("为当前技术栈补充更强的静态检查工具，并将架构边界规则机械化。")
    return fixes, docs


def recommended_style_tools(stack: list[str]) -> tuple[list[str], list[str]]:
    fixes: list[str] = []
    docs: list[str] = ["docs/CODE_STYLE.md", "docs/references/code-style-rules.json"]
    if "node" in stack:
        fixes.append("Node/TS 推荐使用 Prettier 统一格式、ESLint 执行语义与风格规则。")
    if "python" in stack:
        fixes.append("Python 推荐使用 Ruff 统一 format + lint，减少工具重叠。")
    if "go" in stack:
        fixes.append("Go 推荐使用 gofmt 保持格式一致，并用 golangci-lint 聚合常见检查。")
    if "rust" in stack:
        fixes.append("Rust 推荐使用 cargo fmt 与 cargo clippy 作为默认风格与质量入口。")
    if "jvm" in stack:
        fixes.append("JVM 推荐使用 .editorconfig + spotless，以及 ktlint/checkstyle 做风格落地。")
    if "dotnet" in stack:
        fixes.append(".NET 推荐使用 .editorconfig + dotnet format 保持代码风格统一。")
    if not fixes:
        fixes.append("为当前栈选择一个 formatter 和一个语义/风格 linter，并把入口写进 docs/CODE_STYLE.md。")
    return fixes, docs


def lint_arch_import_edges(repo_root: Path, rules: dict[str, Any]) -> list[Issue]:
    modules = rules.get("modules", [])
    constraints = rules.get("rules", [])
    ignore_globs = rules.get("options", {}).get("ignore_globs", [])
    source_roots = rules.get("options", {}).get("source_roots", ["src", "packages"])

    if not modules:
        return []

    module_tags: dict[str, dict[str, str]] = {}
    for m in modules:
        if isinstance(m.get("name"), str):
            tags = m.get("tags") if isinstance(m.get("tags"), dict) else {}
            module_tags[m["name"]] = {str(k): str(v) for k, v in tags.items()}

    def selector_matches(module_name: str | None, tags: dict[str, str], selector: dict[str, Any] | None) -> bool:
        if not selector or not module_name:
            return False
        if selector.get("module") == module_name:
            return True
        tag_sel = selector.get("tag")
        if isinstance(tag_sel, dict):
            for k, v in tag_sel.items():
                if v == "*":
                    if k not in tags:
                        return False
                    continue
                if tags.get(k) != v:
                    return False
            return True
        return False

    issues: list[Issue] = []
    file_paths = [p for p in iter_scannable_files(repo_root, source_roots, ignore_globs) if guess_language(p)]

    for p in file_paths:
        rel = posix_relpath(p, repo_root)
        from_mod = module_for_path(rel, modules)
        if not from_mod:
            continue
        from_tags = module_tags.get(from_mod, {})
        lang = guess_language(p)
        if not lang:
            continue
        text = p.read_text(encoding="utf-8", errors="replace")
        imports = extract_imports(text, lang)
        for imp in imports:
            to_mod = None
            if imp.startswith("."):
                resolved = resolve_relative_import(p, imp)
                if resolved:
                    try:
                        resolved.relative_to(repo_root)
                    except ValueError:
                        resolved = None
                if resolved:
                    to_mod = module_for_path(posix_relpath(resolved, repo_root), modules)
            if not to_mod and not imp.startswith(".") and not imp.startswith("/"):
                for m in modules:
                    for rgx in m.get("import_regexes", []):
                        if re.search(rgx, imp):
                            to_mod = m.get("name")
                            break
                    if to_mod:
                        break
            if not to_mod:
                continue
            to_tags = module_tags.get(to_mod, {})
            for rule in constraints:
                frm = rule.get("from")
                deny = rule.get("deny", [])
                if not selector_matches(from_mod, from_tags, frm):
                    continue
                matched = False
                for d in deny:
                    if selector_matches(to_mod, to_tags, d):
                        matched = True
                        break
                if not matched:
                    continue
                rule_id = rule.get("id") or "unknown_rule"
                msg = rule.get("message") or "不允许的依赖关系。"
                issues.append(
                    Issue(
                        severity="error",
                        code="ARCH_FORBIDDEN_DEP",
                        message=f"{msg} (rule: {rule_id}; from: {from_mod}; to: {to_mod})",
                        fixes=[
                            "将该依赖改为通过允许的边界进入（例如 service/runtime/provider）。",
                            "若该依赖是新架构决策，先更新 docs/design-docs/architecture-layering.md，再更新 docs/references/arch-rules.json。",
                        ],
                        docs=[
                            "docs/design-docs/architecture-layering.md",
                            "docs/references/arch-rules.json",
                            "docs/QUALITY_SCORE.md",
                        ],
                        file=rel,
                    )
                )
    return issues


def lint_style_file_size(repo_root: Path, style_rules: dict[str, Any], arch_rules: dict[str, Any]) -> list[Issue]:
    max_lines = int(style_rules.get("global", {}).get("max_file_lines", 400))
    options = arch_rules.get("options", {})
    source_roots = options.get("source_roots", ["src", "packages"])
    ignore_globs = options.get("ignore_globs", [])
    issues: list[Issue] = []
    for path in iter_scannable_files(repo_root, source_roots, ignore_globs):
        if not guess_language(path):
            continue
        lines = read_lines(path)
        if len(lines) <= max_lines:
            continue
        issues.append(
            Issue(
                severity="warning",
                code="STYLE_FILE_TOO_LARGE",
                message=f"文件过大: {len(lines)} 行，超过建议上限 {max_lines} 行。",
                fixes=[
                    "将文件拆分为更小、更聚焦的模块或函数。",
                    "如果这是合理例外，请在 docs/CODE_STYLE.md 中记录原因。",
                ],
                docs=["docs/CODE_STYLE.md", "docs/references/code-style-rules.json"],
                file=posix_relpath(path, repo_root),
            )
        )
    return issues


def lint_style_banned_patterns(repo_root: Path, style_rules: dict[str, Any], arch_rules: dict[str, Any]) -> list[Issue]:
    patterns = style_rules.get("banned_patterns", [])
    options = arch_rules.get("options", {})
    source_roots = options.get("source_roots", ["src", "packages"])
    ignore_globs = options.get("ignore_globs", [])
    files = iter_scannable_files(repo_root, source_roots, ignore_globs)
    issues: list[Issue] = []
    for path in files:
        rel = posix_relpath(path, repo_root)
        text = path.read_text(encoding="utf-8", errors="replace")
        lines = text.splitlines()
        for pattern in patterns:
            globs = pattern.get("glob", [])
            if globs and not any(fnmatch.fnmatch(rel, g) for g in globs):
                continue
            regex = pattern.get("regex")
            if not regex:
                continue
            compiled = re.compile(regex)
            for idx, line in enumerate(lines, start=1):
                if not compiled.search(line):
                    continue
                issues.append(
                    Issue(
                        severity=str(pattern.get("severity", "error")),
                        code=str(pattern.get("id", "STYLE_BANNED_PATTERN")),
                        message=str(pattern.get("message", "命中禁止风格模式。")),
                        fixes=list(pattern.get("fixes", ["改用项目约定的写法。"])),
                        docs=list(pattern.get("docs", ["docs/CODE_STYLE.md", "docs/references/code-style-rules.json"])),
                        file=rel,
                        line=idx,
                    )
                )
                break
    return issues


def lint_stack_style_presence(repo_root: Path, stack: list[str]) -> list[Issue]:
    issues: list[Issue] = []
    if "node" in stack:
        if not (repo_root / ".prettierrc.json").exists():
            issues.append(
                Issue(
                    severity="warning",
                    code="STYLE_CONFIG_MISSING",
                    message="检测到 Node/TS 项目，但缺少 .prettierrc.json。",
                    fixes=["添加 .prettierrc.json 并将其作为统一格式化配置。"],
                    docs=["docs/CODE_STYLE.md", "docs/references/code-style-rules.json"],
                    file=".prettierrc.json",
                )
            )
        if not (repo_root / "eslint.config.mjs").exists():
            issues.append(
                Issue(
                    severity="warning",
                    code="STYLE_CONFIG_MISSING",
                    message="检测到 Node/TS 项目，但缺少 eslint.config.mjs。",
                    fixes=["添加 eslint.config.mjs 以承接语义与风格规则。"],
                    docs=["docs/CODE_STYLE.md", "docs/references/code-style-rules.json"],
                    file="eslint.config.mjs",
                )
            )
    if "python" in stack and not (repo_root / "ruff.toml").exists():
        issues.append(
            Issue(
                severity="warning",
                code="STYLE_CONFIG_MISSING",
                message="检测到 Python 项目，但缺少 ruff.toml。",
                fixes=["添加 ruff.toml，统一 Python 的 format 与 lint 入口。"],
                docs=["docs/CODE_STYLE.md", "docs/references/code-style-rules.json"],
                file="ruff.toml",
            )
        )
    if "go" in stack and not (repo_root / ".golangci.yml").exists():
        issues.append(
            Issue(
                severity="warning",
                code="STYLE_CONFIG_MISSING",
                message="检测到 Go 项目，但缺少 .golangci.yml。",
                fixes=["添加 .golangci.yml，聚合 gofmt/govet/staticcheck 等常见检查。"],
                docs=["docs/CODE_STYLE.md", "docs/references/code-style-rules.json"],
                file=".golangci.yml",
            )
        )
    if "rust" in stack:
        if not (repo_root / "rustfmt.toml").exists():
            issues.append(
                Issue(
                    severity="warning",
                    code="STYLE_CONFIG_MISSING",
                    message="检测到 Rust 项目，但缺少 rustfmt.toml。",
                    fixes=["添加 rustfmt.toml，统一 Rust 代码格式。"],
                    docs=["docs/CODE_STYLE.md", "docs/references/code-style-rules.json"],
                    file="rustfmt.toml",
                )
            )
        if not (repo_root / "clippy.toml").exists():
            issues.append(
                Issue(
                    severity="warning",
                    code="STYLE_CONFIG_MISSING",
                    message="检测到 Rust 项目，但缺少 clippy.toml。",
                    fixes=["添加 clippy.toml，记录 Rust 的额外风格与复杂度偏好。"],
                    docs=["docs/CODE_STYLE.md", "docs/references/code-style-rules.json"],
                    file="clippy.toml",
                )
            )
    return issues


def lint_recommendations(repo_root: Path, rules: dict[str, Any]) -> list[Issue]:
    stack = detect_stack(repo_root)
    fixes, docs = recommended_stack_rules(stack)
    style_fixes, style_docs = recommended_style_tools(stack)
    modules = rules.get("modules", [])
    constraints = rules.get("rules", [])
    issues: list[Issue] = []
    if len(modules) <= 4 and len(constraints) <= 1:
        issues.append(
            Issue(
                severity="warning",
                code="ARCH_RULES_MINIMAL",
                message="当前 arch-rules.json 规则较少，建议根据项目结构补充分层/分域/包边界规则。",
                fixes=[
                    "在 docs/references/arch-rules.json 中为 domains、layers、packages 补充 modules 与 deny 规则。",
                    *fixes,
                ],
                docs=docs,
                file="docs/references/arch-rules.json",
            )
        )
    if stack:
        issues.append(
            Issue(
                severity="info",
                code="STACK_DETECTED",
                message="检测到项目技术栈: " + ", ".join(stack),
                fixes=[*fixes, *style_fixes],
                docs=[*docs, *style_docs],
            )
        )
    return issues


def lint(repo_root: Path) -> list[Issue]:
    rules = load_arch_rules(repo_root)
    style_rules = load_style_rules(repo_root)
    max_lines = int(rules.get("options", {}).get("max_agents_md_lines", 200))
    stack = detect_stack(repo_root)
    issues: list[Issue] = []
    issues.extend(lint_docs_structure(repo_root))
    issues.extend(lint_agents_md_size(repo_root, max_lines))
    issues.extend(lint_plan_naming(repo_root))
    issues.extend(lint_arch_import_edges(repo_root, rules))
    issues.extend(lint_style_file_size(repo_root, style_rules, rules))
    issues.extend(lint_style_banned_patterns(repo_root, style_rules, rules))
    issues.extend(lint_stack_style_presence(repo_root, stack))
    issues.extend(lint_recommendations(repo_root, rules))
    return issues


def summarize(issues: list[Issue]) -> dict[str, int]:
    counts = {"error": 0, "warning": 0, "info": 0}
    for it in issues:
        if it.severity in counts:
            counts[it.severity] += 1
    return counts


def print_issues_text(issues: list[Issue]) -> None:
    counts = summarize(issues)
    for it in issues:
        loc = ""
        if it.file:
            loc = it.file
            if it.line:
                loc += f":{it.line}"
            loc = f" [{loc}]"
        print(f"[{it.severity}] {it.code}{loc}")
        print(f"message: {it.message}")
        if it.fixes:
            print("fixes:")
            for f in it.fixes:
                print(f"- {f}")
        if it.docs:
            print("docs:")
            for d in it.docs:
                print(f"- {d}")
        print("")
    print(f"HARNESS_LINT_SUMMARY errors={counts['error']} warnings={counts['warning']} infos={counts['info']}")


def print_issues_json(issues: list[Issue]) -> None:
    counts = summarize(issues)
    payload = {
        "summary": counts,
        "issues": [it.to_dict() for it in issues],
    }
    print(json.dumps(payload, ensure_ascii=False))


def main() -> int:
    parser = argparse.ArgumentParser(prog="harness_lint")
    parser.add_argument("--format", choices=["text", "json"], default="text")
    sub = parser.add_subparsers(dest="cmd", required=True)
    sub.add_parser("lint")
    args = parser.parse_args()

    repo_root = Path(os.getcwd()).resolve()
    if args.cmd == "lint":
        try:
            issues = lint(repo_root)
        except FileNotFoundError as e:
            issue = Issue(
                severity="error",
                code="DOCS_MISSING",
                message=f"缺少必需文件: {e}",
                fixes=["补齐 docs-first 结构后重试。"],
                docs=["docs/index.md", "docs/PLANS.md"],
            )
            if args.format == "json":
                print_issues_json([issue])
            else:
                print_issues_text([issue])
            return 2
        counts = summarize(issues)
        if issues:
            if args.format == "json":
                print_issues_json(issues)
            else:
                print_issues_text(issues)
        return 1 if counts["error"] > 0 else 0
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
