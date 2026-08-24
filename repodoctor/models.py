from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any


SEVERITY_WEIGHT = {
    "critical": 4,
    "high": 3,
    "medium": 2,
    "low": 1,
    "info": 0,
}


@dataclass
class Finding:
    category: str
    severity: str
    title: str
    message: str
    recommendation: str
    evidence: list[str] = field(default_factory=list)
    score_impact: int = 0

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass
class ScanResult:
    path: str
    project_type: str
    languages: list[str]
    file_count: int
    total_bytes: int
    score: int
    grade: str
    findings: list[Finding]
    category_scores: dict[str, int]
    summary: str = ""
    ai_summary: str | None = None

    def to_dict(self) -> dict[str, Any]:
        return {
            "path": self.path,
            "project_type": self.project_type,
            "languages": self.languages,
            "file_count": self.file_count,
            "total_bytes": self.total_bytes,
            "score": self.score,
            "grade": self.grade,
            "category_scores": self.category_scores,
            "findings": [f.to_dict() for f in self.findings],
            "summary": self.summary,
            "ai_summary": self.ai_summary,
        }
