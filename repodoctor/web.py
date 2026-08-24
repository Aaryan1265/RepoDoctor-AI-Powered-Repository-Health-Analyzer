from __future__ import annotations

import tempfile
from pathlib import Path

from fastapi import FastAPI, Form, HTTPException
from fastapi.responses import HTMLResponse, JSONResponse, Response
from fastapi.templating import Jinja2Templates
from fastapi.staticfiles import StaticFiles
from starlette.requests import Request

from .ai import generate_ai_summary
from .core import run_scan
from .loader import cleanup_temp, resolve_source
from .reporters import write_html


BASE = Path(__file__).parent

templates = Jinja2Templates(
    directory=str(BASE / "templates")
)

app = FastAPI(
    title="RepoDoctor",
    version="1.0.0",
)

# Serve CSS, JavaScript, images, etc.
app.mount(
    "/static",
    StaticFiles(directory=str(BASE / "static")),
    name="static",
)


@app.get("/", response_class=HTMLResponse)
def home(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="index.html",
        context={"request": request},
    )


@app.post("/api/scan")
def scan(
    source: str = Form(...),
    ai: bool = Form(False),
    github_token: str = Form(""),
):
    temp_root = None

    try:
        source = source.strip()
        github_token = github_token.strip()

        root, temp_root = resolve_source(
            source,
            github_token=github_token or None,
        )

        result = run_scan(root)

        if ai:
            result.ai_summary = generate_ai_summary(result)

        return JSONResponse(
            result.to_dict()
        )

    except Exception as exc:
        raise HTTPException(
            status_code=400,
            detail=str(exc),
        )

    finally:
        cleanup_temp(temp_root)


@app.post("/api/report/html")
def report_html(payload: dict):
    from .models import Finding, ScanResult

    try:
        result = ScanResult(
            path=payload["path"],
            project_type=payload["project_type"],
            languages=payload["languages"],
            file_count=payload["file_count"],
            total_bytes=payload["total_bytes"],
            score=payload["score"],
            grade=payload["grade"],
            findings=[
                Finding(**x)
                for x in payload["findings"]
            ],
            category_scores=payload["category_scores"],
            summary=payload.get("summary", ""),
            ai_summary=payload.get("ai_summary"),
        )

        temp = Path(
            tempfile.mkstemp(
                suffix=".html"
            )[1]
        )

        try:
            write_html(result, temp)

            data = temp.read_text(
                encoding="utf-8"
            )

            return Response(
                data,
                media_type="text/html",
            )

        finally:
            temp.unlink(
                missing_ok=True
            )

    except Exception as exc:
        raise HTTPException(
            status_code=400,
            detail=str(exc),
        )