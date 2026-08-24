from __future__ import annotations

from pathlib import Path

from .detector import detect_languages, detect_project_type, iter_files
from .models import ScanResult
from .scoring import build_summary, calculate_category_scores, calculate_score, grade
from .scanner import scan_all


def run_scan(root: Path, max_file_size: int = 1_000_000) -> ScanResult:
    findings = scan_all(root, max_file_size=max_file_size)
    files = list(iter_files(root))
    total_bytes = sum(p.stat().st_size for p in files if p.exists())

    score = calculate_score(findings)
    return ScanResult(
        path=str(root),
        project_type=detect_project_type(root),
        languages=detect_languages(root),
        file_count=len(files),
        total_bytes=total_bytes,
        score=score,
        grade=grade(score),
        findings=findings,
        category_scores=calculate_category_scores(findings),
        summary=build_summary(findings, score),
    )
