from __future__ import annotations

from collections import defaultdict

from .models import Finding, ScanResult


CATEGORY_BASE = {
    "Structure": 15,
    "Documentation": 15,
    "Testing": 15,
    "CI/CD": 10,
    "Security": 20,
    "Dependencies": 10,
    "Maintainability": 15,
}


def calculate_category_scores(findings: list[Finding]) -> dict[str, int]:
    impacts = defaultdict(int)
    for finding in findings:
        impacts[finding.category] += finding.score_impact

    scores = {}
    for category, maximum in CATEGORY_BASE.items():
        scores[category] = max(0, round(maximum - min(maximum, impacts[category])))
    return scores


def calculate_score(findings: list[Finding]) -> int:
    category_scores = calculate_category_scores(findings)
    return round(sum(category_scores.values()) / sum(CATEGORY_BASE.values()) * 100)


def grade(score: int) -> str:
    if score >= 90:
        return "A"
    if score >= 80:
        return "B"
    if score >= 70:
        return "C"
    if score >= 60:
        return "D"
    return "F"


def build_summary(findings: list[Finding], score: int) -> str:
    critical = sum(f.severity == "critical" for f in findings)
    high = sum(f.severity == "high" for f in findings)
    if not findings:
        return f"Repository health is excellent at {score}/100 with no findings."
    return (
        f"RepoDoctor scored this repository {score}/100. "
        f"It found {len(findings)} finding(s), including {critical} critical and {high} high-severity issue(s). "
        f"Review the prioritized findings before treating the score as a substitute for human review."
    )
