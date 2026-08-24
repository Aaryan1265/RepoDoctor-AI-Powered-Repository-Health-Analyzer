# 🩺 RepoDoctor

**AI-powered repository health analyzer and code intelligence platform.**

RepoDoctor analyzes software repositories and turns engineering signals into a clear **0–100 health score**, prioritized findings, and actionable recommendations.

It supports **local repositories, public GitHub repositories, and private GitHub repositories**. An optional AI layer can generate an executive code-review summary based on RepoDoctor's deterministic findings.

> RepoDoctor follows an evidence-first approach: deterministic scanners produce the health score and findings, while AI is used only as an optional explanation layer.

---

## ✨ Features

### 🔎 Repository Analysis

- Repository structure detection
- Project-type detection
- Programming-language detection
- File and repository-size analysis
- Documentation checks
- Test-suite checks
- CI/CD checks
- Dependency-file inspection
- Large-file and repository-bloat detection
- Python complexity heuristics
- Duplicate-line detection

### 🔐 Security Analysis

- `.env` file detection
- Secret-pattern detection
- Unsafe configuration detection
- Evidence-based security findings
- Severity classification

### 📊 Health Scoring

- Weighted **0–100 repository health score**
- A–F health grade
- Category-level scores
- Severity-weighted findings
- Prioritized recommendations

### 🐙 GitHub Support

RepoDoctor supports:

- Public GitHub repositories
- Private GitHub repositories
- GitHub Personal Access Token authentication
- Local repository folders

Private repositories can be scanned using a GitHub token with read-only repository access.

### 🤖 Optional AI Code Review

RepoDoctor can optionally generate an AI-powered executive summary containing:

1. What is healthy
2. The highest-priority improvements
3. A practical next step

The AI summary is based on RepoDoctor's existing evidence and does **not** determine the health score.

### 📄 Reports

Generate:

- JSON reports
- Markdown reports
- HTML reports

### 🌐 Web Application

RepoDoctor includes a FastAPI web interface with:

- Repository source input
- Private GitHub token support
- Optional AI analysis
- Health score dashboard
- Category scores
- Finding cards
- AI code-review summary
- Repository statistics

### 💻 CLI

RepoDoctor can also be used entirely from the command line.

### 🐳 Docker

Docker support is included for running RepoDoctor in a containerized environment.

### 🧪 Automated Testing

The project includes an automated `pytest` test suite covering:

- Project detection
- Language detection
- Security scanning
- Finding detection
- Health scoring
- Grade calculation

### ⚙️ Continuous Integration

GitHub Actions automatically runs the test suite when changes are pushed or pull requests are opened.

---

# 🚀 Quick Start

## Windows PowerShell

Clone the repository:

```powershell
git clone https://github.com/Aaryan1265/RepoDoctor-AI-Powered-Repository-Health-Analyzer.git
cd RepoDoctor-AI-Powered-Repository-Health-Analyzer
```

Create a virtual environment:

```powershell
python -m venv .venv
```

Activate it:

```powershell
.\.venv\Scripts\Activate.ps1
```

Install dependencies:

```powershell
pip install -r requirements.txt
```

Run a scan:

```powershell
python -m repodoctor.cli scan .
```

---

## macOS / Linux

```bash
git clone https://github.com/Aaryan1265/RepoDoctor-AI-Powered-Repository-Health-Analyzer.git
cd RepoDoctor-AI-Powered-Repository-Health-Analyzer
```

Create a virtual environment:

```bash
python3 -m venv .venv
```

Activate it:

```bash
source .venv/bin/activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Run a scan:

```bash
python -m repodoctor.cli scan .
```

---

# 📁 Generated Reports

By default, RepoDoctor writes reports to:

```text
repo-doctor-report/
├── report.json
├── report.md
├── report.html
└── summary.md
```

The generated report directory is ignored by Git.

---

# 🐙 Scanning GitHub Repositories

## Public Repository

A public GitHub repository can be scanned without authentication:

```bash
python -m repodoctor.cli scan https://github.com/psf/requests
```

RepoDoctor downloads the repository archive into a temporary directory, analyzes it, and removes the temporary files after the scan.

It does not modify the target repository.

---

## Private Repository

Private repositories require a GitHub Personal Access Token with read-only access to the repository.

The web application provides a **GitHub token** field for authenticated scans.

For security:

- Tokens are not stored in the repository
- Tokens should never be committed to Git
- Read-only repository permissions are sufficient
- The token is used only to authenticate the GitHub repository download

### Recommended GitHub permissions

For a fine-grained GitHub token:

```text
Repository access:
    Only select repositories

Repository permissions:
    Contents → Read-only
    Metadata → Read-only
```

---

# 🌐 Web Application

Start the FastAPI application:

```bash
uvicorn repodoctor.web:app --reload
```

Then open:

```text
http://127.0.0.1:8000
```

The web interface supports:

- Local folder scanning
- Public GitHub repository scanning
- Private GitHub repository scanning
- GitHub token authentication
- Repository health scores
- Category breakdown
- Prioritized findings
- Repository statistics
- Optional AI summaries

---

# 🤖 Optional AI Analysis

RepoDoctor works without an AI provider.

AI analysis is an optional layer on top of the deterministic repository analysis.

## Configure OpenRouter

### Windows PowerShell

```powershell
$env:OPENROUTER_API_KEY="your-key"
```

Optional model configuration:

```powershell
$env:OPENROUTER_MODEL="openai/gpt-4o-mini"
```

Then run:

```bash
python -m repodoctor.cli scan . --ai
```

The AI receives the repository's existing evidence and generates an executive summary.

### Important

The AI does **not** generate the repository health score.

The scoring system remains deterministic and evidence-based.

---

# 🧠 Architecture

```text
                 GitHub URL / Local Folder
                           │
                           ▼
                    Repository Loader
                           │
                           ▼
                    Project Detector
                           │
                           ▼
              ┌──────────────────────────┐
              │   Deterministic Scanners │
              │                          │
              │   Structure              │
              │   Documentation          │
              │   Testing                │
              │   CI/CD                  │
              │   Security               │
              │   Dependencies           │
              │   Complexity             │
              │   Repository Bloat       │
              │   Duplicate Lines        │
              └────────────┬─────────────┘
                           │
                           ▼
                    Finding Engine
                           │
                           ▼
                    Health Scoring
                           │
             ┌─────────────┼─────────────┐
             ▼             ▼             ▼
           JSON           MD            HTML
                           │
                           ▼
                    Optional AI Layer
                           │
                           ▼
                    Executive Summary
```

---

# 🏗️ Project Structure

```text
RepoDoctor/
│
├── repodoctor/
│   ├── __init__.py
│   ├── cli.py
│   ├── models.py
│   ├── loader.py
│   ├── detector.py
│   ├── scanner.py
│   ├── scoring.py
│   ├── reporters.py
│   ├── ai.py
│   ├── web.py
│   │
│   ├── templates/
│   │   └── index.html
│   │
│   └── static/
│       └── style.css
│
├── tests/
│   ├── test_detector.py
│   ├── test_scanners.py
│   └── test_scoring.py
│
├── demo_repo/
│
├── .github/
│   └── workflows/
│       └── tests.yml
│
├── Dockerfile
├── .dockerignore
├── .gitignore
├── BUILD_TEST_RESULT.txt
├── pyproject.toml
├── requirements.txt
├── SECURITY.md
├── CONTRIBUTING.md
├── LICENSE
└── README.md
```

---

# 💻 CLI Usage

Scan the current directory:

```bash
python -m repodoctor.cli scan .
```

Scan a local repository:

```bash
python -m repodoctor.cli scan D:\Projects\my-project
```

Scan a public GitHub repository:

```bash
python -m repodoctor.cli scan https://github.com/owner/repository
```

Summarize an existing report:

```bash
python -m repodoctor.cli summarize repo-doctor-report/report.json
```

Generate an HTML report:

```bash
python -m repodoctor.cli html repo-doctor-report/report.json
```

Check the installed version:

```bash
python -m repodoctor.cli version
```

---

# ⚙️ Useful CLI Options

Specify an output directory:

```bash
python -m repodoctor.cli scan . --out my-report
```

Fail when the health score is below a threshold:

```bash
python -m repodoctor.cli scan . --fail-under 75
```

Limit the maximum file size analyzed:

```bash
python -m repodoctor.cli scan . --max-file-size 1000000
```

Enable AI analysis:

```bash
python -m repodoctor.cli scan . --ai
```

The `--fail-under` option exits with status code `1` when the repository health score falls below the specified threshold, making it useful in CI pipelines.

---

# 🧪 Testing

Run the complete test suite:

```bash
python -m pytest -q
```

The test suite covers:

- Project detection
- Language detection
- README detection
- Security scanning
- Secret detection
- Health scoring
- Grade boundaries

The current local test suite passes all **8 tests**.

---

# ⚙️ GitHub Actions

RepoDoctor includes a GitHub Actions workflow:

```text
.github/workflows/tests.yml
```

The workflow:

1. Checks out the repository
2. Sets up Python 3.11
3. Installs dependencies
4. Installs RepoDoctor
5. Runs the complete pytest suite

This ensures changes are automatically tested before they are considered production-ready.

---

# 🐳 Docker

Build the Docker image:

```bash
docker build -t repodoctor .
```

Run the application:

```bash
docker run --rm -p 8000:8000 repodoctor
```

Then open:

```text
http://127.0.0.1:8000
```

---

# 🔐 Security

RepoDoctor is designed to inspect repositories without executing arbitrary repository code.

The scanner reads:

- Text files
- Source files
- Configuration files
- Repository metadata
- File-system metadata

It does not execute arbitrary programs from the scanned repository.

### GitHub tokens

GitHub tokens should:

- Be stored outside the repository
- Never be hard-coded into source code
- Never be committed to Git
- Use the minimum permissions required

For private repositories, a fine-grained token with read-only repository access is recommended.

### AI API keys

OpenRouter API keys should also be provided through environment variables:

```powershell
$env:OPENROUTER_API_KEY="your-key"
```

Never commit API keys to GitHub.

---

# 📊 Health Score

RepoDoctor produces a weighted health score from **0 to 100**.

The analysis considers categories such as:

```text
Structure
Documentation
Testing
CI/CD
Security
Dependencies
Maintainability
```

Findings are assigned severity levels:

```text
CRITICAL
HIGH
MEDIUM
LOW
```

The final score is calculated by the deterministic scoring engine.

AI analysis does not alter the score.

---

# 🛣️ Roadmap

### Completed

- [x] Deterministic repository scanner
- [x] Repository structure detection
- [x] Project-type detection
- [x] Language detection
- [x] Health scoring
- [x] Severity-based findings
- [x] Security scanning
- [x] Documentation checks
- [x] Testing checks
- [x] CI/CD checks
- [x] Dependency inspection
- [x] Repository-bloat detection
- [x] Complexity heuristics
- [x] Duplicate-line detection
- [x] JSON reports
- [x] Markdown reports
- [x] HTML reports
- [x] Local repository scanning
- [x] Public GitHub repository scanning
- [x] Private GitHub repository scanning
- [x] GitHub token authentication
- [x] FastAPI web interface
- [x] Optional AI summary
- [x] Docker support
- [x] Automated pytest suite
- [x] GitHub Actions CI

### Future

- [ ] GitHub App integration
- [ ] Pull-request comments
- [ ] SARIF export
- [ ] Dependency vulnerability API integration
- [ ] Historical health-score tracking
- [ ] Repository comparison
- [ ] Automated fix suggestions with human approval
- [ ] GitHub pull-request quality gates
- [ ] Repository health trends and dashboards

---

# 🎯 Why RepoDoctor?

Modern development teams use many different tools to understand repository quality.

RepoDoctor brings several engineering signals together into one simple health report.

Instead of asking:

> "Is this repository healthy?"

RepoDoctor attempts to answer:

> **"What's healthy, what's wrong, how serious is it, and what should I fix first?"**

The project demonstrates practical software-engineering concepts including:

- Python application architecture
- Static repository analysis
- Security-oriented scanning
- API integration
- GitHub authentication
- FastAPI
- CLI development
- Automated testing
- CI/CD
- Docker
- AI integration
- Report generation

---

# 📜 License

MIT License

See [`LICENSE`](LICENSE) for the full license text.

---

# 👨‍💻 Author

**Aaryan Shukla**

Built as a portfolio project demonstrating software engineering, repository analysis, automation, and AI-assisted developer tooling.
