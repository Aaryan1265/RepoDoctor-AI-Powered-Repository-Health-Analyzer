from __future__ import annotations

import re
from collections import Counter
from pathlib import Path

from .detector import IGNORE_DIRS, iter_files
from .models import Finding


TEXT_EXTENSIONS = {
    ".py", ".js", ".jsx", ".ts", ".tsx", ".java", ".c", ".h", ".cpp", ".cs",
    ".go", ".rs", ".php", ".rb", ".kt", ".swift", ".sql", ".html", ".css",
    ".md", ".yml", ".yaml", ".json", ".toml", ".ini", ".cfg", ".txt", ".sh",
}

SECRET_PATTERNS = [
    (r"(?i)(api[_-]?key|secret[_-]?key|access[_-]?token)\s*[:=]\s*['\"][A-Za-z0-9_\-]{16,}['\"]", "Possible hard-coded secret"),
    (r"(?i)aws_access_key_id\s*[:=]\s*[A-Z0-9]{16,}", "Possible AWS access key"),
    (r"ghp_[A-Za-z0-9]{30,}", "Possible GitHub personal access token"),
    (r"sk-[A-Za-z0-9]{20,}", "Possible API key"),
]

CATEGORY_ORDER = [
    "Structure",
    "Documentation",
    "Testing",
    "CI/CD",
    "Security",
    "Dependencies",
    "Maintainability",
]


def _read_text(path: Path, limit: int = 2_000_000) -> str:
    try:
        if path.stat().st_size > limit:
            return ""
        return path.read_text(encoding="utf-8", errors="ignore")
    except OSError:
        return ""


def scan_structure(root: Path) -> list[Finding]:
    findings = []
    names = {p.name.lower() for p in root.iterdir() if p.is_file()}

    if "readme.md" not in names and "readme" not in names:
        findings.append(Finding(
            "Structure", "medium", "README is missing",
            "The repository has no README file at its root.",
            "Add a README covering purpose, setup, usage, and examples.",
            ["Expected README.md at repository root"], 8,
        ))

    if ".gitignore" not in names:
        findings.append(Finding(
            "Structure", "low", ".gitignore is missing",
            "The repository does not define common files that should stay out of version control.",
            "Add a language-appropriate .gitignore.",
            ["Expected .gitignore at repository root"], 4,
        ))

    source_count = sum(1 for p in iter_files(root) if p.suffix.lower() in {".py",".js",".ts",".java",".go",".rs",".cs"})
    if source_count == 0:
        findings.append(Finding(
            "Structure", "high", "No recognizable source files",
            "RepoDoctor could not identify common source-code files.",
            "Verify that the repository contains its source code.",
            ["Recognized source file count: 0"], 15,
        ))

    return findings


def scan_docs(root: Path) -> list[Finding]:
    findings = []
    readme = root / "README.md"
    if not readme.exists():
        return findings
    text = _read_text(readme)
    lower = text.lower()
    checks = [
        ("installation/setup", ["install", "setup", "getting started"]),
        ("usage", ["usage", "run", "quick start", "quickstart"]),
        ("project purpose", ["purpose", "overview", "about", "description"]),
    ]
    missing = [label for label, terms in checks if not any(term in lower for term in terms)]
    if missing:
        findings.append(Finding(
            "Documentation", "low", "README has documentation gaps",
            "The README does not clearly cover: " + ", ".join(missing) + ".",
            "Add concise sections for each missing topic.",
            [f"Missing topics: {', '.join(missing)}"], min(6, 2 * len(missing)),
        ))
    if len(text.strip()) < 300:
        findings.append(Finding(
            "Documentation", "medium", "README is very short",
            "The README contains less than 300 characters.",
            "Document setup, architecture, usage, and limitations.",
            [f"README characters: {len(text.strip())}"], 5,
        ))
    return findings


def scan_tests(root: Path) -> list[Finding]:
    findings = []
    test_files = [
        p for p in iter_files(root)
        if p.name.startswith("test_") or p.name.endswith("_test.py")
        or "test" in {part.lower() for part in p.parts}
    ]
    if not test_files:
        findings.append(Finding(
            "Testing", "medium", "No test suite detected",
            "No obvious test files or test directories were found.",
            "Add automated tests for core business logic and failure cases.",
            ["Detected test files: 0"], 10,
        ))
    return findings


def scan_ci(root: Path) -> list[Finding]:
    findings = []
    workflow_dir = root / ".github" / "workflows"
    if not workflow_dir.exists() or not any(workflow_dir.glob("*.y*ml")):
        findings.append(Finding(
            "CI/CD", "low", "CI workflow is missing",
            "No GitHub Actions workflow was detected.",
            "Add CI to run tests and quality checks on pushes and pull requests.",
            ["Expected .github/workflows/*.yml"], 4,
        ))
    return findings


def scan_security(root: Path) -> list[Finding]:
    findings = []
    env_file = root / ".env"
    if env_file.exists():
        findings.append(Finding(
            "Security", "high", ".env file is present",
            "A dotenv file exists inside the scanned repository.",
            "Remove secrets from version control and use environment variables or secret storage.",
            [str(env_file.relative_to(root))], 15,
        ))

    for path in iter_files(root):
        if path.name in {".env.example", "README.md", "package-lock.json"}:
            continue
        text = _read_text(path)
        if not text:
            continue
        for pattern, label in SECRET_PATTERNS:
            if re.search(pattern, text):
                findings.append(Finding(
                    "Security", "critical", label,
                    f"A secret-like value was detected in {path.relative_to(root)}.",
                    "Replace the value with an environment variable and rotate the exposed credential.",
                    [str(path.relative_to(root))], 25,
                ))
                break

    return findings


def scan_dependencies(root: Path) -> list[Finding]:
    findings = []
    dependency_files = [
        "requirements.txt", "pyproject.toml", "package.json",
        "package-lock.json", "poetry.lock", "Pipfile", "go.mod",
        "Cargo.toml", "pom.xml", "build.gradle",
    ]
    if not any((root / name).exists() for name in dependency_files):
        findings.append(Finding(
            "Dependencies", "medium", "Dependency manifest is missing",
            "No common dependency manifest was found.",
            "Add a package/dependency manifest appropriate for the project.",
            [f"Checked: {', '.join(dependency_files)}"], 8,
        ))
    return findings


def scan_maintainability(root: Path, max_file_size: int = 1_000_000) -> list[Finding]:
    findings = []
    oversized = []
    duplicate_counter = Counter()
    python_complex = []

    for path in iter_files(root):
        try:
            size = path.stat().st_size
        except OSError:
            continue

        if size > max_file_size:
            oversized.append(f"{path.relative_to(root)} ({size:,} bytes)")

        if path.suffix.lower() in TEXT_EXTENSIONS:
            text = _read_text(path)
            for line in text.splitlines():
                normalized = re.sub(r"\s+", " ", line.strip())
                if len(normalized) >= 40 and not normalized.startswith(("#", "//", "/*", "*")):
                    duplicate_counter[normalized] += 1

            if path.suffix == ".py":
                for match in re.finditer(r"(?m)^(\s*)def\s+(\w+)\s*\(", text):
                    start = match.end()
                    next_defs = re.search(r"(?m)^\s*def\s+\w+\s*\(", text[start:])
                    end = start + next_defs.start() if next_defs else len(text)
                    lines = text[start:end].count("\n") + 1
                    if lines > 80:
                        python_complex.append(f"{path.relative_to(root)}:{match.group(2)} ~{lines} lines")

    if oversized:
        findings.append(Finding(
            "Maintainability", "medium", "Large files detected",
            "Some files are unusually large and may be harder to maintain.",
            "Split large modules into focused components where appropriate.",
            oversized[:10], min(10, 3 + len(oversized)),
        ))

    duplicates = [f"{count}× {line[:120]}" for line, count in duplicate_counter.items() if count >= 3]
    if duplicates:
        findings.append(Finding(
            "Maintainability", "low", "Repeated code patterns detected",
            "The scanner found repeated long lines across the repository.",
            "Review repeated logic and extract reusable functions where it improves clarity.",
            duplicates[:8], min(8, len(duplicates)),
        ))

    if python_complex:
        findings.append(Finding(
            "Maintainability", "medium", "Long Python functions detected",
            "Some Python functions are over 80 lines by a simple heuristic.",
            "Break large functions into smaller units with single responsibilities.",
            python_complex[:10], min(10, len(python_complex) * 2),
        ))

    return findings


def scan_all(root: Path, max_file_size: int = 1_000_000) -> list[Finding]:
    findings = []
    for scanner in (
        scan_structure,
        scan_docs,
        scan_tests,
        scan_ci,
        scan_security,
        scan_dependencies,
    ):
        findings.extend(scanner(root))
    findings.extend(scan_maintainability(root, max_file_size=max_file_size))
    return findings
