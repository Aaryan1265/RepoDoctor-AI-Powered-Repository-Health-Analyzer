from __future__ import annotations

from pathlib import Path


LANGUAGE_MAP = {
    ".py": "Python",
    ".js": "JavaScript",
    ".jsx": "JavaScript",
    ".ts": "TypeScript",
    ".tsx": "TypeScript",
    ".java": "Java",
    ".c": "C",
    ".h": "C/C++",
    ".cpp": "C++",
    ".cs": "C#",
    ".go": "Go",
    ".rs": "Rust",
    ".php": "PHP",
    ".rb": "Ruby",
    ".kt": "Kotlin",
    ".swift": "Swift",
    ".sql": "SQL",
    ".html": "HTML",
    ".css": "CSS",
}


IGNORE_DIRS = {
    ".git", ".venv", "venv", "node_modules", "__pycache__",
    ".pytest_cache", ".mypy_cache", "dist", "build", ".next",
}


def iter_files(root: Path):
    for path in root.rglob("*"):
        if not path.is_file():
            continue
        if any(part in IGNORE_DIRS for part in path.parts):
            continue
        yield path


def detect_languages(root: Path) -> list[str]:
    languages = set()
    for path in iter_files(root):
        if path.suffix.lower() in LANGUAGE_MAP:
            languages.add(LANGUAGE_MAP[path.suffix.lower()])
    return sorted(languages)


def detect_project_type(root: Path) -> str:
    names = {p.name.lower() for p in root.iterdir() if p.is_file()}

    if "pyproject.toml" in names or "requirements.txt" in names or any(root.glob("*.py")):
        return "Python project"
    if "package.json" in names:
        return "Node.js / JavaScript project"
    if "pom.xml" in names or "build.gradle" in names:
        return "Java project"
    if "go.mod" in names:
        return "Go project"
    if "cargo.toml" in names:
        return "Rust project"
    if "dockerfile" in names:
        return "Containerized application"
    return "Generic software project"
