from pathlib import Path

from repodoctor.scanner import scan_all, scan_security


def test_missing_readme_is_detected(tmp_path: Path):
    (tmp_path / "main.py").write_text("print('hello')")
    findings = scan_all(tmp_path)
    assert any(f.title == "README is missing" for f in findings)


def test_env_is_detected(tmp_path: Path):
    (tmp_path / ".env").write_text("SECRET=hello")
    findings = scan_security(tmp_path)
    assert any(".env file is present" in f.title for f in findings)


def test_secret_pattern_is_detected(tmp_path: Path):
    (tmp_path / "config.py").write_text('api_key = "sk-abcdefghijklmnopqrstuvwxyz123456"')
    findings = scan_security(tmp_path)
    assert any(f.severity == "critical" for f in findings)
