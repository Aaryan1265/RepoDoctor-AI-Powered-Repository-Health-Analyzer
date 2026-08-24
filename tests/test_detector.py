from pathlib import Path

from repodoctor.detector import detect_languages, detect_project_type


def test_detect_python_project(tmp_path: Path):
    (tmp_path / "main.py").write_text("print('hello')")
    (tmp_path / "requirements.txt").write_text("fastapi")
    assert detect_project_type(tmp_path) == "Python project"
    assert "Python" in detect_languages(tmp_path)


def test_detect_node_project(tmp_path: Path):
    (tmp_path / "package.json").write_text("{}")
    (tmp_path / "app.ts").write_text("console.log('x')")
    assert "Node.js" in detect_project_type(tmp_path)
    assert "TypeScript" in detect_languages(tmp_path)
