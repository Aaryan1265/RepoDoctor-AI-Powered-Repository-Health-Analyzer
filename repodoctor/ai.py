from __future__ import annotations

import os
from typing import Any

import httpx

from .models import ScanResult


def build_ai_prompt(result: ScanResult) -> str:
    findings = "\n".join(
        f"- [{f.severity}] {f.title}: {f.message} Evidence: {', '.join(f.evidence)}"
        for f in result.findings
    )
    return f"""You are a senior software engineer reviewing a repository.

Repository:
- Project type: {result.project_type}
- Languages: {", ".join(result.languages)}
- Files: {result.file_count}
- Score: {result.score}/100

Evidence-based findings:
{findings or "- None"}

Write a concise executive summary:
1. What is healthy.
2. The three highest-priority improvements.
3. One practical next step.

Do not invent facts that are not present in the evidence.
"""


def generate_ai_summary(result: ScanResult) -> str | None:
    key = os.getenv("OPENROUTER_API_KEY")
    if not key:
        return None

    model = os.getenv("OPENROUTER_MODEL", "openai/gpt-4o-mini")
    prompt = build_ai_prompt(result)
    payload: dict[str, Any] = {
        "model": model,
        "messages": [
            {"role": "system", "content": "You are a precise repository health reviewer."},
            {"role": "user", "content": prompt},
        ],
        "temperature": 0.2,
    }

    try:
        with httpx.Client(timeout=45) as client:
            response = client.post(
                "https://openrouter.ai/api/v1/chat/completions",
                headers={
                    "Authorization": f"Bearer {key}",
                    "Content-Type": "application/json",
                    "HTTP-Referer": "http://localhost:8000",
                    "X-Title": "RepoDoctor",
                },
                json=payload,
            )
            response.raise_for_status()
            data = response.json()
            return data["choices"][0]["message"]["content"].strip()
    except Exception as exc:
        return f"AI analysis was unavailable: {exc}"
