from fastapi import FastAPI, Request, File, UploadFile, Form
from fastapi.responses import HTMLResponse, FileResponse, Response
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
import time
from typing import List, Dict
import io

app = FastAPI(title="Intelligent CV Analyzer")

# Create directories if they don't exist
import os
os.makedirs("templates", exist_ok=True)
os.makedirs("static", exist_ok=True)

app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")

# String Matching Algorithms
class StringMatcher:
    @staticmethod
    def brute_force(text: str, pattern: str):
        n, m = len(text), len(pattern)
        comparisons, matches = 0, 0
        for i in range(n - m + 1):
            j = 0
            while j < m:
                comparisons += 1
                if text[i + j] != pattern[j]:
                    break
                j += 1
            if j == m:
                matches += 1
        return matches, comparisons

    @staticmethod
    def rabin_karp(text: str, pattern: str, prime=101):
        n, m = len(text), len(pattern)
        comparisons, matches = 0, 0
        if m == 0 or n < m:
            return matches, comparisons

        pattern_hash = text_hash = 0
        h = 1
        for i in range(m-1):
            h = (h * 256) % prime
        for i in range(m):
            pattern_hash = (256 * pattern_hash + ord(pattern[i])) % prime
            text_hash = (256 * text_hash + ord(text[i])) % prime

        for i in range(n - m + 1):
            comparisons += 1
            if pattern_hash == text_hash:
                for j in range(m):
                    comparisons += 1
                    if text[i+j] != pattern[j]:
                        break
                else:
                    matches += 1
            if i < n - m:
                text_hash = (256 * (text_hash - ord(text[i]) * h) + ord(text[i+m])) % prime
                if text_hash < 0:
                    text_hash += prime
        return matches, comparisons

    @staticmethod
    def kmp(text: str, pattern: str):
        def compute_lps(pattern):
            lps = [0] * len(pattern)
            length, i = 0, 1
            while i < len(pattern):
                if pattern[i] == pattern[length]:
                    length += 1
                    lps[i] = length
                    i += 1
                else:
                    if length != 0:
                        length = lps[length-1]
                    else:
                        lps[i] = 0
                        i += 1
            return lps

        n, m = len(text), len(pattern)
        comparisons, matches = 0, 0
        if m == 0:
            return matches, comparisons

        lps = compute_lps(pattern)
        i = j = 0
        while i < n:
            comparisons += 1
            if pattern[j] == text[i]:
                i += 1
                j += 1
            if j == m:
                matches += 1
                j = lps[j-1]
            elif i < n and pattern[j] != text[i]:
                if j != 0:
                    j = lps[j-1]
                else:
                    i += 1
        return matches, comparisons

class CVAnalyzer:
    def __init__(self):
        self.matcher = StringMatcher()
        self.jobs = {
            "data_scientist": {
                "title": "Data Scientist",
                "mandatory": ["python", "machine learning", "sql", "data analysis", "statistics"],
                "optional": ["deep learning", "tensorflow", "pytorch", "pandas", "numpy", "scikit-learn"]
            },
            "web_developer": {
                "title": "Web Developer", 
                "mandatory": ["javascript", "html", "css", "react", "node.js"],
                "optional": ["vue", "angular", "mongodb", "express", "typescript", "bootstrap"]
            },
            "software_tester": {
                "title": "Software Tester",
                "mandatory": ["testing", "selenium", "test cases", "qa", "automation"],
                "optional": ["junit", "cypress", "performance testing", "manual testing", "bug tracking"]
            }
        }

    def extract_text(self, file: UploadFile) -> str:
        content = file.file.read()
        if file.filename.endswith('.pdf'):
            try:
                import PyPDF2
                pdf_reader = PyPDF2.PdfReader(io.BytesIO(content))
                return " ".join([page.extract_text() or "" for page in pdf_reader.pages]).lower()
            except:
                return "Sample text for PDF processing"
        elif file.filename.endswith('.docx'):
            try:
                import docx
                doc = docx.Document(io.BytesIO(content))
                return "\n".join([para.text for para in doc.paragraphs]).lower()
            except:
                return "Sample text for DOCX processing"
        else:
            return content.decode('utf-8').lower()

    def analyze(self, cv_text: str, job_key: str, algorithm: str = "kmp") -> Dict:
        job = self.jobs[job_key]
        all_keywords = job["mandatory"] + job["optional"]
        
        results = {
            "job_title": job["title"],
            "algorithm": algorithm,
            "matched_keywords": [],
            "missing_mandatory": job["mandatory"][:],
            "missing_optional": job["optional"][:],
            "scores": {},
            "performance": {},
            "job_description": job
        }
        
        start_time = time.time()
        total_comparisons = 0
        
        for keyword in all_keywords:
            if algorithm == "brute_force":
                matches, comparisons = self.matcher.brute_force(cv_text, keyword)
            elif algorithm == "rabin_karp":
                matches, comparisons = self.matcher.rabin_karp(cv_text, keyword)
            else:
                matches, comparisons = self.matcher.kmp(cv_text, keyword)
            
            total_comparisons += comparisons
            
            if matches > 0:
                results["matched_keywords"].append({"keyword": keyword, "matches": matches})
                if keyword in results["missing_mandatory"]:
                    results["missing_mandatory"].remove(keyword)
                if keyword in results["missing_optional"]:
                    results["missing_optional"].remove(keyword)
        
        # Calculate scores
        mandatory_matched = len(job["mandatory"]) - len(results["missing_mandatory"])
        optional_matched = len(job["optional"]) - len(results["missing_optional"])
        
        mandatory_score = (mandatory_matched / len(job["mandatory"])) * 100
        optional_score = (optional_matched / len(job["optional"])) * 100
        overall_score = (mandatory_matched + optional_matched) / (len(job["mandatory"]) + len(job["optional"])) * 100
        
        results["scores"] = {
            "mandatory_score": round(mandatory_score, 2),
            "optional_score": round(optional_score, 2),
            "overall_score": round(overall_score, 2),
            "mandatory_matched": mandatory_matched,
            "optional_matched": optional_matched,
            "total_mandatory": len(job["mandatory"]),
            "total_optional": len(job["optional"])
        }
        
        results["performance"] = {
            "execution_time": round((time.time() - start_time) * 1000, 2),
            "total_comparisons": total_comparisons
        }
        
        return results

analyzer = CVAnalyzer()

@app.get("/", response_class=HTMLResponse)
async def home(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})


@app.get("/favicon.ico")
async def favicon():
    """Serve a favicon if present under static/, otherwise return 204 No Content.

    This avoids noisy 404 log lines when browsers request /favicon.ico.
    """
    favicon_path = os.path.join("static", "favicon.ico")
    if os.path.exists(favicon_path):
        return FileResponse(favicon_path)
    return Response(status_code=204)

@app.post("/analyze")
async def analyze_cv(
    request: Request,
    cv_file: UploadFile = File(...),
    job_type: str = Form(...),
    algorithm: str = Form("kmp")
):
    try:
        cv_text = analyzer.extract_text(cv_file)
        results = analyzer.analyze(cv_text, job_type, algorithm)
        return templates.TemplateResponse("index.html", {"request": request, "results": results})
    except Exception as e:
        return templates.TemplateResponse("index.html", {"request": request, "error": str(e)})

@app.get("/compare")
async def compare_algorithms(request: Request):
    # Prepare scenarios: small vs large, single vs multiple keywords
    job = analyzer.jobs["data_scientist"]
    skills = job["mandatory"] + job["optional"]
    filler = "Experienced in building data pipelines, feature engineering and model evaluation."
    sample_small = (" ".join(skills) + " " + filler)
    # create a large text by repeating the small sample
    sample_large = sample_small * 2000

    scenarios = {
        "small_single": (sample_small, [skills[0]]),
        "small_multi": (sample_small, skills[:10]),
        "large_single": (sample_large, [skills[0]]),
        "large_multi": (sample_large, skills[:10]),
    }

    comparison_results = {}
    for scenario_name, (text, patterns) in scenarios.items():
        comparison_results[scenario_name] = {}
        for algo in ["brute_force", "rabin_karp", "kmp"]:
            start_time = time.time()
            total_comparisons = 0
            total_matches = 0
            # run each pattern sequentially to simulate keyword list matching
            for pat in patterns:
                if algo == "brute_force":
                    matches, comparisons = analyzer.matcher.brute_force(text, pat)
                elif algo == "rabin_karp":
                    matches, comparisons = analyzer.matcher.rabin_karp(text, pat)
                else:
                    matches, comparisons = analyzer.matcher.kmp(text, pat)
                total_matches += matches
                total_comparisons += comparisons
            exec_time_ms = round((time.time() - start_time) * 1000, 3)
            comparison_results[scenario_name][algo] = {
                "execution_time": exec_time_ms,
                "comparisons": total_comparisons,
                "matches": total_matches,
                "patterns_count": len(patterns)
            }

    return templates.TemplateResponse("index.html", {"request": request, "comparison_results": comparison_results})

if __name__ == "__main__":
    import uvicorn
    # Bind to all interfaces (0.0.0.0) so the server is reachable from other machines
    # on the network. Many users expect to open http://localhost:8000 in a browser
    # — but uvicorn logs the bound address as 0.0.0.0. To avoid confusion we print
    # a friendly list of URLs that can be used to access the server locally or from
    # the LAN before starting uvicorn.
    import socket

    def _gather_ipv4_addresses():
        ips = set()
        # always include loopback
        ips.add("127.0.0.1")
        try:
            # gather addresses for the hostname
            for res in socket.getaddrinfo(socket.gethostname(), None):
                ip = res[4][0]
                # ignore IPv6 for now
                if ':' not in ip:
                    ips.add(ip)
        except Exception:
            pass
        # try to get the primary outbound address (works even offline)
        try:
            s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            s.connect(("8.8.8.8", 80))
            ips.add(s.getsockname()[0])
            s.close()
        except Exception:
            pass
        return sorted(ips)

    bind_host = "127.0.0.1"
    port = 8000
    print("Starting server; accessible URLs (local only):")
    print(f"  -> http://{bind_host}:{port}/")
    print("(server is bound to 127.0.0.1 and is accessible only from the local machine)")

    uvicorn.run(app, host=bind_host, port=port)