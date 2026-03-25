from __future__ import annotations

import json
import py_compile
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path


SKILL_ROOT = Path(__file__).resolve().parent.parent

REQUIRED_TEMPLATE_FILES = [
    "SKILL.md",
    "references/scaffold-spec.md",
    "templates/repository-lint/scripts-harness_lint.py",
    "templates/repository-lint/pre-commit-config.yaml",
    "templates/repository-lint/docs-references-arch-rules.json",
    "templates/repository-style/docs-CODE_STYLE.md",
    "templates/repository-style/docs-references-code-style-rules.json",
    "templates/repository-style/editorconfig",
    "templates/repository-style/stacks/node/.prettierrc.json",
    "templates/repository-style/stacks/node/eslint.config.mjs",
    "templates/repository-style/stacks/python/ruff.toml",
    "templates/repository-style/stacks/go/.golangci.yml",
    "templates/repository-style/stacks/rust/rustfmt.toml",
    "templates/repository-style/stacks/rust/clippy.toml",
    "templates/repository-style/stacks/jvm/STYLE-SETUP.md",
    "templates/repository-style/stacks/dotnet/STYLE-SETUP.md",
]


def write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def copy_template(source_rel: str, target_root: Path, dest_rel: str) -> None:
    source = SKILL_ROOT / source_rel
    dest = target_root / dest_rel
    dest.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(source, dest)


def check_required_templates() -> dict[str, object]:
    missing = [rel for rel in REQUIRED_TEMPLATE_FILES if not (SKILL_ROOT / rel).exists()]
    return {"ok": not missing, "missing": missing}


def check_json_templates() -> dict[str, object]:
    checked: list[str] = []
    for rel in [
        "evals/evals.json",
        "templates/repository-lint/docs-references-arch-rules.json",
        "templates/repository-style/docs-references-code-style-rules.json",
    ]:
        with (SKILL_ROOT / rel).open("r", encoding="utf-8") as handle:
            json.load(handle)
        checked.append(rel)
    return {"ok": True, "checked": checked}


def check_python_compile() -> dict[str, object]:
    target = SKILL_ROOT / "templates/repository-lint/scripts-harness_lint.py"
    py_compile.compile(str(target), doraise=True)
    return {"ok": True, "checked": [str(target.relative_to(SKILL_ROOT))]}


def materialize_sample_repo(repo_root: Path) -> None:
    write_text(repo_root / "README.md", "# Sample Repo\n")
    write_text(repo_root / "AGENTS.md", "# Agents\n\n- Keep this file short.\n")
    write_text(repo_root / "ARCHITECTURE.md", "# Architecture\n")
    copy_template("templates/repository-style/editorconfig", repo_root, ".editorconfig")
    copy_template("templates/repository-lint/pre-commit-config.yaml", repo_root, ".pre-commit-config.yaml")
    copy_template("templates/repository-lint/scripts-harness_lint.py", repo_root, "scripts/harness_lint.py")
    write_text(repo_root / "docs/index.md", "# Docs Index\n")
    copy_template("templates/repository-style/docs-CODE_STYLE.md", repo_root, "docs/CODE_STYLE.md")
    write_text(repo_root / "docs/PLANS.md", "# Plans\n")
    write_text(repo_root / "docs/exec-plans/index.md", "# Exec Plans\n")
    (repo_root / "docs/exec-plans/active").mkdir(parents=True, exist_ok=True)
    (repo_root / "docs/exec-plans/completed").mkdir(parents=True, exist_ok=True)
    write_text(repo_root / "docs/exec-plans/active/2026-03-25-001-demo-work/plan.md", "# Plan\n")
    write_text(repo_root / "docs/exec-plans/active/2026-03-25-001-demo-work/verify.md", "# Verify\n")
    write_text(repo_root / "docs/exec-plans/completed/2026-03-24-002-finished-work/plan.md", "# Plan\n")
    write_text(repo_root / "docs/exec-plans/completed/2026-03-24-002-finished-work/verify.md", "# Verify\n")
    write_text(repo_root / "docs/exec-plans/completed/2026-03-24-002-finished-work/reflection.md", "# Reflection\n")
    write_text(repo_root / "docs/product-specs/project-brief.md", "# Project Brief\n")
    write_text(repo_root / "docs/references/stack-notes.md", "# Stack Notes\n")
    copy_template("templates/repository-lint/docs-references-arch-rules.json", repo_root, "docs/references/arch-rules.json")
    copy_template("templates/repository-style/docs-references-code-style-rules.json", repo_root, "docs/references/code-style-rules.json")
    write_text(repo_root / "package.json", "{\"name\": \"sample-repo\"}\n")
    write_text(
        repo_root / "src/ui/demo.ts",
        "export function demo() {\n  console.log('debug')\n}\n",
    )
    large_file = "\n".join(f"export const line{i} = {i}" for i in range(1, 402)) + "\n"
    write_text(repo_root / "src/service/large.ts", large_file)


def run_sample_lint() -> dict[str, object]:
    with tempfile.TemporaryDirectory(prefix="harness-v1-") as temp_dir:
        repo_root = Path(temp_dir)
        materialize_sample_repo(repo_root)
        result = subprocess.run(
            [sys.executable, "scripts/harness_lint.py", "--format", "json", "lint"],
            cwd=repo_root,
            capture_output=True,
            text=True,
            check=False,
        )
        payload = json.loads(result.stdout)
        codes = [issue["code"] for issue in payload["issues"]]
        required_codes = {"no_console_log", "STYLE_FILE_TOO_LARGE", "STYLE_CONFIG_MISSING", "STACK_DETECTED"}
        missing_codes = sorted(code for code in required_codes if code not in codes)
        return {
            "ok": result.returncode == 1 and not missing_codes,
            "returncode": result.returncode,
            "summary": payload["summary"],
            "codes": codes,
            "missing_codes": missing_codes,
            "stderr": result.stderr,
        }


def main() -> int:
    report = {
        "templates": check_required_templates(),
        "json": check_json_templates(),
        "python_compile": check_python_compile(),
        "sample_lint": run_sample_lint(),
    }
    report["ok"] = all(section.get("ok", False) for key, section in report.items() if key != "ok")
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0 if report["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
