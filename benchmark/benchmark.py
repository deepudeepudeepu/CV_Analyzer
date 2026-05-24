import time
import csv
import os
from statistics import mean
import math

OUTPUT_DIR = os.path.join(os.path.dirname(__file__), "results")
os.makedirs(OUTPUT_DIR, exist_ok=True)


def brute_force(text: str, pattern: str):
    n, m = len(text), len(pattern)
    comparisons = 0
    matches = 0
    if m == 0 or n < m:
        return matches, comparisons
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


def rabin_karp(text: str, pattern: str, prime=100007):
    n, m = len(text), len(pattern)
    comparisons = 0
    matches = 0
    if m == 0 or n < m:
        return matches, comparisons

    pattern_hash = text_hash = 0
    h = 1
    base = 256
    for i in range(m - 1):
        h = (h * base) % prime
    for i in range(m):
        pattern_hash = (base * pattern_hash + ord(pattern[i])) % prime
        text_hash = (base * text_hash + ord(text[i])) % prime

    for i in range(n - m + 1):
        comparisons += 1
        if pattern_hash == text_hash:
            for j in range(m):
                comparisons += 1
                if text[i + j] != pattern[j]:
                    break
            else:
                matches += 1
        if i < n - m:
            text_hash = (base * (text_hash - ord(text[i]) * h) + ord(text[i + m])) % prime
            if text_hash < 0:
                text_hash += prime
    return matches, comparisons


def kmp(text: str, pattern: str):
    def compute_lps(pat):
        lps = [0] * len(pat)
        length = 0
        i = 1
        while i < len(pat):
            if pat[i] == pat[length]:
                length += 1
                lps[i] = length
                i += 1
            else:
                if length != 0:
                    length = lps[length - 1]
                else:
                    lps[i] = 0
                    i += 1
        return lps

    n, m = len(text), len(pattern)
    comparisons = 0
    matches = 0
    if m == 0 or n < m:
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
            j = lps[j - 1]
        elif i < n and pattern[j] != text[i]:
            if j != 0:
                j = lps[j - 1]
            else:
                i += 1
    return matches, comparisons


ALGORITHMS = {
    "brute_force": brute_force,
    "rabin_karp": rabin_karp,
    "kmp": kmp,
}


def make_text(sample_words: str, repeat: int):
    return (sample_words + " ") * repeat


def measure_search(text: str, patterns, algo_name: str, runs: int = 3):
    func = ALGORITHMS[algo_name]
    times = []
    comps = []
    for _ in range(runs):
        start = time.perf_counter()
        total_comparisons = 0
        total_matches = 0
        # search each pattern sequentially (simulates multiple keyword search)
        for pat in patterns:
            matches, comparisons = func(text, pat)
            total_matches += matches
            total_comparisons += comparisons
        end = time.perf_counter()
        times.append((end - start) * 1000)  # ms
        comps.append(total_comparisons)
    return {
        "time_ms_mean": mean(times),
        "time_ms_std": (max(times) - min(times)) / 2 if len(times) > 1 else 0,
        "comparisons_mean": mean(comps),
        "comparisons_std": (max(comps) - min(comps)) / 2 if len(comps) > 1 else 0,
        "runs": runs,
    }


def run_bench():
    # sample skills and filler text
    skills = [
        "python", "machine learning", "sql", "data analysis", "statistics",
        "deep learning", "tensorflow", "pytorch", "pandas", "numpy",
    ]

    filler = "Experienced in building data pipelines, feature engineering and model evaluation."
    sample_small = (" ".join(skills) + " " + filler)  # ~ short CV
    # Large CV: repeat sample many times to create ~200KB-500KB size
    repeat_for_large = 2000  # tune for size; 2000 repeats -> large text
    sample_large = make_text(sample_small, repeat_for_large)

    scenarios = [
        ("small_single", sample_small, [skills[0]]),
        ("small_multi", sample_small, skills[:10]),
        ("large_single", sample_large, [skills[0]]),
        ("large_multi", sample_large, skills[:10]),
    ]

    rows = []
    for scenario_name, text, patterns in scenarios:
        text_size_kb = len(text.encode('utf-8')) / 1024.0
        print(f"Running scenario {scenario_name} (text {text_size_kb:.1f} KB) ...")
        for algo in ALGORITHMS:
            result = measure_search(text, patterns, algo, runs=3)
            row = {
                "scenario": scenario_name,
                "text_kb": round(text_size_kb, 2),
                "algo": algo,
                "patterns_count": len(patterns),
                "time_ms_mean": round(result["time_ms_mean"], 3),
                "time_ms_std": round(result["time_ms_std"], 3),
                "comparisons_mean": int(result["comparisons_mean"]),
                "comparisons_std": int(result["comparisons_std"]),
            }
            rows.append(row)

    csv_path = os.path.join(OUTPUT_DIR, "benchmark_results.csv")
    with open(csv_path, "w", newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)

    try:
        import matplotlib.pyplot as plt

        # Two charts: execution time and comparisons for each scenario grouped by algo
        for metric in ["time_ms_mean", "comparisons_mean"]:
            for scenario in sorted(set(r["scenario"] for r in rows)):
                items = [r for r in rows if r["scenario"] == scenario]
                algos = [r["algo"] for r in items]
                values = [r[metric] for r in items]
                plt.figure(figsize=(7, 4))
                bars = plt.bar(algos, values, color=["#4c78a8", "#f58518", "#e45756"])
                plt.title(f"{metric} — {scenario}")
                plt.ylabel(metric)
                for bar, val in zip(bars, values):
                    plt.text(bar.get_x() + bar.get_width() / 2, val, f"{val}", ha='center', va='bottom')
                png_path = os.path.join(OUTPUT_DIR, f"{scenario}_{metric}.png")
                plt.tight_layout()
                plt.savefig(png_path)
                plt.close()

        print(f"Benchmark complete. CSV and charts written to: {OUTPUT_DIR}")
    except Exception as e:
        print("Matplotlib not available or failed to draw charts:", e)
        print(f"CSV written to: {csv_path}")


if __name__ == '__main__':
    run_bench()
