from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from . import __version__
from .ai import generate_ai_summary
from .core import run_scan
from .loader import cleanup_temp, resolve_source
from .models import ScanResult
from .reporters import write_html, write_json, write_markdown


def save_reports(result: ScanResult, output: Path) -> None:
    output.mkdir(parents=True, exist_ok=True)
    write_json(result, output / "report.json")
    write_markdown(result, output / "report.md")
    write_html(result, output / "report.html")
    (output / "summary.md").write_text(
        f"# RepoDoctor Summary\n\n{result.summary}\n\n"
        f"**Score:** {result.score}/100 ({result.grade})\n",
        encoding="utf-8",
    )


def command_scan(args: argparse.Namespace) -> int:
    temp_root = None
    try:
        root, temp_root = resolve_source(args.source)
        result = run_scan(root, max_file_size=args.max_file_size)
        if args.ai:
            result.ai_summary = generate_ai_summary(result)
        output = Path(args.out)
        save_reports(result, output)

        print(f"\nRepoDoctor scanned: {root}")
        print(f"Health score: {result.score}/100 ({result.grade})")
        print(f"Findings: {len(result.findings)}")
        print(f"Report: {output.resolve()}\n")

        if args.fail_under is not None and result.score < args.fail_under:
            return 1
        return 0
    finally:
        cleanup_temp(temp_root)


def command_summarize(args: argparse.Namespace) -> int:
    data = json.loads(Path(args.report).read_text(encoding="utf-8"))
    lines = [
        "# RepoDoctor Priority Summary",
        "",
        f"**Score:** {data['score']}/100 ({data['grade']})",
        "",
        data.get("summary", ""),
        "",
        "## Priority findings",
        "",
    ]
    findings = sorted(
        data.get("findings", []),
        key=lambda x: {"critical": 0, "high": 1, "medium": 2, "low": 3, "info": 4}.get(x["severity"], 9),
    )
    for finding in findings[:10]:
        lines.append(f"- **{finding['severity'].upper()}** — {finding['title']}: {finding['recommendation']}")
    out = Path(args.out) if args.out else Path(args.report).with_name("summary.md")
    out.write_text("\n".join(lines), encoding="utf-8")
    print(out.resolve())
    return 0


def command_html(args: argparse.Namespace) -> int:
    data = json.loads(Path(args.report).read_text(encoding="utf-8"))
    from .models import Finding
    result = ScanResult(
        path=data["path"],
        project_type=data["project_type"],
        languages=data["languages"],
        file_count=data["file_count"],
        total_bytes=data["total_bytes"],
        score=data["score"],
        grade=data["grade"],
        findings=[Finding(**x) for x in data["findings"]],
        category_scores=data["category_scores"],
        summary=data.get("summary", ""),
        ai_summary=data.get("ai_summary"),
    )
    out = Path(args.out) if args.out else Path(args.report).with_name("report.html")
    write_html(result, out)
    print(out.resolve())
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(prog="repodoctor", description="Repository health and code intelligence")
    sub = parser.add_subparsers(dest="command", required=True)

    scan = sub.add_parser("scan", help="Scan a local repository or public GitHub URL")
    scan.add_argument("source")
    scan.add_argument("--out", default="repo-doctor-report")
    scan.add_argument("--fail-under", type=int)
    scan.add_argument("--max-file-size", type=int, default=1_000_000)
    scan.add_argument("--ai", action="store_true")
    scan.set_defaults(func=command_scan)

    summary = sub.add_parser("summarize", help="Create a compact summary from report.json")
    summary.add_argument("report")
    summary.add_argument("--out")
    summary.set_defaults(func=command_summarize)

    html = sub.add_parser("html", help="Regenerate HTML from report.json")
    html.add_argument("report")
    html.add_argument("--out")
    html.set_defaults(func=command_html)

    version = sub.add_parser("version")
    version.set_defaults(func=lambda _: print(f"RepoDoctor {__version__}") or 0)

    args = parser.parse_args()
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
