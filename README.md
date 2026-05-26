# Intelligent CV Analyzer

A **FastAPI** web application and experimental benchmarking suite that extracts text from uploaded resumes (`.pdf`, `.docx`, or plain text) and evaluates candidate skill alignment against target job roles using three classic string-matching algorithms: **Brute Force**, **Rabin-Karp**, and **Knuth-Morris-Pratt (KMP)**.

## Key Features

- **Multi-Format Resume Parsing:** Extracts lowercase text from `.pdf` (`PyPDF2`), `.docx` (`python-docx`), and UTF-8 plain-text uploads.
- **Role-Based Skill Scoring:** Evaluates resumes against three predefined roles (`Data Scientist`, `Web Developer`, `Software Tester`), returning:
  - Matched keywords and occurrence counts
  - Missing mandatory and optional skills
  - Mandatory %, optional %, and overall weighted match scores
  - Execution time (ms) and total character comparisons
- **Algorithm Comparison Route (`GET /compare`):** Benchmarks all three algorithms across four synthetic workload scenarios (`small_single`, `small_multi`, `large_single`, `large_multi`).
- **Standalone Benchmark Harness (`benchmark/benchmark.py`):** Measures mean execution time and comparison counts across repeated runs, exports `benchmark_results.csv`, and generates comparison bar charts (`matplotlib`).
- **LaTeX Technical Report (`report/`):** Documents algorithm design, pseudocode, system architecture, and empirical trade-offs.

---

## Algorithms Implemented

| Algorithm | Preprocessing | Average Time | Worst-Case Time | Mechanism |
| :--- | :--- | :--- | :--- | :--- |
| **Brute Force** | None | $O(n \cdot m)$ | $O(n \cdot m)$ | Sliding window character-by-character check |
| **Rabin-Karp** | $O(m)$ | $O(n + m)$ | $O(n \cdot m)$ | Base-256 rolling hash with modulus verification |
| **KMP (Default)** | $O(m)$ | $O(n + m)$ | $O(n + m)$ | Longest Proper Prefix-Suffix (`LPS`) failure table |

---

## Predefined Job Profiles

| Role Key | Title | Mandatory Skills | Optional Skills |
| :--- | :--- | :--- | :--- |
| `data_scientist` | Data Scientist | `python`, `machine learning`, `sql`, `data analysis`, `statistics` | `deep learning`, `tensorflow`, `pytorch`, `pandas`, `numpy`, `scikit-learn` |
| `web_developer` | Web Developer | `javascript`, `html`, `css`, `react`, `node.js` | `vue`, `angular`, `mongodb`, `express`, `typescript`, `bootstrap` |
| `software_tester` | Software Tester | `testing`, `selenium`, `test cases`, `qa`, `automation` | `junit`, `cypress`, `performance testing`, `manual testing`, `bug tracking` |

---

## Repository Structure

```text
CV_Analyzer/
├── main.py                              # FastAPI app, StringMatcher, CVAnalyzer, and routes
├── requirements.txt                     # Python dependencies (FastAPI, Uvicorn, PyPDF2, python-docx, Jinja2)
├── templates/
│   └── index.html                       # Jinja2 web interface for CV upload and comparison results
├── static/
│   └── style.css                        # UI styling
├── benchmark/
│   └── benchmark.py                     # Standalone CLI benchmark generating CSV and PNG charts
├── report/
│   ├── main.tex                         # LaTeX experimental report
│   └── cv_analyzer_report/main.tex      # Report copy
└── .gitignore
```

---

## Prerequisites & Setup

- **Python 3.9+**

1. Clone the repository and create a virtual environment:
   ```bash
   git clone https://github.com/deepudeepudeepu/CV_Analyzer.git
   cd CV_Analyzer
   python -m venv .venv
   # Windows: .venv\Scripts\activate  |  macOS/Linux: source .venv/bin/activate
   ```
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
   *(Optional, for chart generation in `benchmark/benchmark.py`)*:
   ```bash
   pip install matplotlib
   ```

---

## Running the Application

Start the local FastAPI server:
```bash
python main.py
```
The server binds to `http://127.0.0.1:8000/`.

### Web Routes & API Endpoints

| Method | Path | Parameters / Description |
| :--- | :--- | :--- |
| `GET` | `/` | Renders the main CV Analyzer upload and comparison UI (`templates/index.html`). |
| `POST` | `/analyze` | Form upload with `cv_file` (PDF/DOCX/TXT), `job_type` (`data_scientist`, `web_developer`, `software_tester`), and `algorithm` (`kmp`, `rabin_karp`, `brute_force`). |
| `GET` | `/compare` | Runs the 4 synthetic benchmark scenarios across all 3 algorithms and displays timing/comparison metrics. |
| `GET` | `/favicon.ico` | Serves `static/favicon.ico` if present, or returns HTTP `204 No Content`. |

---

## Running Benchmarks

Execute the standalone benchmarking harness from the repository root:
```bash
python benchmark/benchmark.py
```
This runs 3 iterations per algorithm across `small_single`, `small_multi`, `large_single`, and `large_multi` texts and outputs:
- `benchmark/results/benchmark_results.csv`
- `benchmark/results/<scenario>_time_ms_mean.png` & `<scenario>_comparisons_mean.png` *(when `matplotlib` is installed)*
