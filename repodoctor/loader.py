from __future__ import annotations

import shutil
import tempfile
import zipfile
from pathlib import Path
from urllib.parse import urlparse

import httpx


GITHUB_API_HEADERS = {
    "Accept": "application/vnd.github+json",
    "User-Agent": "RepoDoctor/1.0",
}


def is_github_url(value: str) -> bool:
    parsed = urlparse(value.strip())

    return (
        parsed.scheme in {"http", "https"}
        and parsed.netloc.lower() in {
            "github.com",
            "www.github.com",
        }
    )


def parse_github_url(url: str) -> tuple[str, str]:
    parsed = urlparse(url.strip())

    parts = [
        part
        for part in parsed.path.strip("/").split("/")
        if part
    ]

    if len(parts) < 2:
        raise ValueError(
            "GitHub URL must look like "
            "https://github.com/owner/repository"
        )

    owner = parts[0]
    repo = parts[1].removesuffix(".git")

    return owner, repo


def download_github_repo(
    url: str,
    github_token: str | None = None,
) -> tuple[Path, Path]:

    owner, repo = parse_github_url(url)

    archive_url = (
        f"https://api.github.com/repos/"
        f"{owner}/{repo}/zipball"
    )

    temp_root = Path(
        tempfile.mkdtemp(prefix="repodoctor-")
    )

    archive = temp_root / "repository.zip"

    headers = dict(GITHUB_API_HEADERS)

    token = (github_token or "").strip()

    if token:
        headers["Authorization"] = f"Bearer {token}"

    try:

        with httpx.Client(
            timeout=90,
            follow_redirects=True,
            headers=headers,
        ) as client:

            response = client.get(archive_url)

            if response.status_code == 401:
                raise ValueError(
                    "GitHub authentication failed. "
                    "Check your GitHub token."
                )

            if response.status_code == 403:
                raise ValueError(
                    "GitHub denied access. "
                    "Your token may not have permission to read this repository."
                )

            if response.status_code == 404:
                if token:
                    raise ValueError(
                        "GitHub repository was not found or your token "
                        "does not have access to it."
                    )

                raise ValueError(
                    "GitHub repository was not found. "
                    "If it is private, provide a GitHub token."
                )

            response.raise_for_status()

            archive.write_bytes(response.content)

        extract_root = temp_root / "source"
        extract_root.mkdir(parents=True, exist_ok=True)

        with zipfile.ZipFile(archive) as zip_file:
            zip_file.extractall(extract_root)

        children = [
            path
            for path in extract_root.iterdir()
            if path.is_dir()
        ]

        if len(children) == 1:
            repo_root = children[0]
        else:
            repo_root = extract_root

        return repo_root, temp_root

    except Exception:
        cleanup_temp(temp_root)
        raise


def resolve_source(
    source: str,
    github_token: str | None = None,
) -> tuple[Path, Path | None]:

    source = source.strip()

    if not source:
        raise ValueError(
            "Repository source cannot be empty."
        )

    path = Path(source).expanduser()

    if path.exists() and path.is_dir():
        return path.resolve(), None

    if is_github_url(source):
        return download_github_repo(
            source,
            github_token=github_token,
        )

    raise FileNotFoundError(
        f"Repository path does not exist: {source}"
    )


def cleanup_temp(
    temp_root: Path | None,
) -> None:

    if temp_root and temp_root.exists():
        shutil.rmtree(
            temp_root,
            ignore_errors=True,
        )