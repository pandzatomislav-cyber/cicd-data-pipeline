# ⚙️ CI/CD Automated Data Pipeline

A fully tested, containerised data pipeline with a complete **CI/CD workflow** — automated unit tests, code coverage, Docker build, and end-to-end container validation on every push.

---

## CI/CD Flow

```
Git Push
    │
    ▼
┌─────────────────────────────────────────────────────┐
│                   GitHub Actions                     │
│                                                      │
│  JOB 1: Test                                         │
│  ├── Install dependencies                            │
│  ├── pytest tests/ (14 tests)                        │
│  └── Coverage report (pipeline/)                     │
│         │                                            │
│         │  (only runs if tests pass)                 │
│         ▼                                            │
│  JOB 2: Build                                        │
│  ├── docker build                                    │
│  └── docker run (end-to-end validation)              │
└─────────────────────────────────────────────────────┘
```

---

## Pipeline Stages

```
Extract          Transform              Load
───────          ─────────              ────
Simulate    →    Daily returns    →    SQLite DB
market data      Moving averages        + CSV
(365 days)       Volatility (30d)       + bullish_days
                 VWAP                     view
                 Trend signal
                 Data quality checks
```

---

## Test Coverage

| Module | Tests | What's Covered |
|---|---|---|
| `pipeline/extract.py` | 6 | Schema, nulls, OHLCV integrity, custom ticker |
| `pipeline/transform.py` | 5 | Indicators, trend values, row reduction, VWAP bounds |
| `pipeline/load.py` | 3 | DB creation, CSV creation, output validation |

---

## Tech Stack

| Layer | Tool |
|---|---|
| Language | Python 3.11 |
| Data processing | Pandas, NumPy |
| Testing | pytest + pytest-cov |
| Container | Docker (multi-stage build) |
| CI/CD | GitHub Actions |
| Storage | SQLite |

---

## Project Structure

```
cicd-data-pipeline/
├── main.py                      # Pipeline orchestrator
├── Dockerfile                   # Multi-stage Docker build
├── requirements.txt
├── .github/
│   └── workflows/
│       └── ci.yml               # Test → Build → Run
├── pipeline/
│   ├── extract.py               # Market data generation
│   ├── transform.py             # Technical indicators + QA
│   └── load.py                  # SQLite + CSV output
└── tests/
    ├── test_extract.py
    ├── test_transform.py
    └── test_load.py
```

---

## Run Locally

```bash
# Clone the repo
git clone https://github.com/pandzatomislav-cyber/cicd-data-pipeline
cd cicd-data-pipeline

# Install dependencies
pip install -r requirements.txt

# Run tests
pytest tests/ -v --cov=pipeline

# Run the pipeline
python main.py
```

## Run with Docker

```bash
# Build the image
docker build -t cicd-data-pipeline .

# Run the pipeline in a container
docker run --rm cicd-data-pipeline
```

---

## Author

**Tomislav Pandza**
Dubai, UAE | [pandza.tomislav@gmail.com](mailto:pandza.tomislav@gmail.com) | [GitHub](https://github.com/pandzatomislav-cyber)

*Studying Microsoft Azure (AZ-900) and Google Cloud Associate Cloud Engineer certifications.*
