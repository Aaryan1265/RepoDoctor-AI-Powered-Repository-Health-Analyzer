from __future__ import annotations

import html
import json
from pathlib import Path

from .models import ScanResult


def write_json(result: ScanResult, path: Path) -> None:
    path.write_text(json.dumps(result.to_dict(), indent=2), encoding="utf-8")


def write_markdown(result: ScanResult, path: Path) -> None:
    lines = [
        "# RepoDoctor Health Report",
        "",
        f"**Health score:** {result.score}/100 ({result.grade})",
        f"**Project type:** {result.project_type}",
        f"**Languages:** {', '.join(result.languages) or 'Not detected'}",
        f"**Files:** {result.file_count:,}",
        f"**Repository size:** {result.total_bytes:,} bytes",
        "",
        "## Summary",
        "",
        result.summary,
        "",
        "## Category scores",
        "",
    ]
    for category, score in result.category_scores.items():
        lines.append(f"- **{category}:** {score}")
    lines += ["", "## Findings", ""]
    if not result.findings:
        lines.append("No findings detected.")
    else:
        for i, finding in enumerate(result.findings, 1):
            lines += [
                f"### {i}. [{finding.severity.upper()}] {finding.title}",
                "",
                finding.message,
                "",
                f"**Recommendation:** {finding.recommendation}",
                "",
            ]
            if finding.evidence:
                lines.append("**Evidence:**")
                lines.extend(f"- `{item}`" for item in finding.evidence)
                lines.append("")
    if result.ai_summary:
        lines += ["## AI executive summary", "", result.ai_summary, ""]
    path.write_text("\n".join(lines), encoding="utf-8")


def write_html(result: ScanResult, path: Path) -> None:
    finding_html = ""
    for finding in result.findings:
        evidence = "".join(f"<li><code>{html.escape(x)}</code></li>" for x in finding.evidence)
        finding_html += f"""
        <article class="finding {html.escape(finding.severity)}">
          <div class="badge">{html.escape(finding.severity.upper())}</div>
          <h3>{html.escape(finding.title)}</h3>
          <p>{html.escape(finding.message)}</p>
          <p><strong>Recommendation:</strong> {html.escape(finding.recommendation)}</p>
          <ul>{evidence}</ul>
        </article>
        """

    categories = "".join(
        f'<div class="category"><span>{html.escape(k)}</span><strong>{v}</strong></div>'
        for k, v in result.category_scores.items()
    )

    document = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>RepoDoctor Report</title>
<style>
body{{font-family:Inter,system-ui,sans-serif;background:#0b1020;color:#e8edf7;margin:0;padding:32px}}
main{{max-width:1100px;margin:auto}}
.hero{{background:linear-gradient(135deg,#18254a,#11172d);padding:28px;border-radius:20px}}
.score{{font-size:64px;font-weight:800}}
.grid{{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:12px;margin:20px 0}}
.card,.finding{{background:#141c31;border:1px solid #263352;border-radius:14px;padding:18px}}
.category{{display:flex;justify-content:space-between;padding:12px 0;border-bottom:1px solid #263352}}
.finding{{margin:12px 0;border-left:5px solid #64748b}}
.finding.critical{{border-left-color:#ef4444}} .finding.high{{border-left-color:#f97316}}
.finding.medium{{border-left-color:#eab308}} .finding.low{{border-left-color:#22c55e}}
.badge{{display:inline-block;font-size:12px;font-weight:700;letter-spacing:.08em;color:#b7c4df}}
code{{color:#b9d8ff}}
a{{color:#8ab4ff}}
</style>
</head>
<body><main>
<section class="hero">
<div class="score">{result.score}<small>/100</small></div>
<h1>RepoDoctor Health Report</h1>
<p>{html.escape(result.summary)}</p>
</section>
<div class="grid">
<div class="card"><strong>Grade</strong><br>{result.grade}</div>
<div class="card"><strong>Project</strong><br>{html.escape(result.project_type)}</div>
<div class="card"><strong>Files</strong><br>{result.file_count:,}</div>
<div class="card"><strong>Size</strong><br>{result.total_bytes:,} bytes</div>
</div>
<section class="card"><h2>Category scores</h2>{categories}</section>
<section><h2>Findings</h2>{finding_html or '<div class="card">No findings detected.</div>'}</section>
</main></body></html>"""
    path.write_text(document, encoding="utf-8")
