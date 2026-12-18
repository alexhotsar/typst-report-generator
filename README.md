# Automated Academic Report Generator (Python + Typst)

A high-speed data-driven document generation pipeline built with **Python** and **Typst**, benchmarked against **LaTeX (`pdflatex`)**.

## Overview
- **Input:** Structured JSON student records (grades & assigned calculus equations).
- **Template (`report.typ`):** Native JSON parsing, dynamic tables, inline visual progress bars, and automated GPA calculation.
- **Benchmark (`run_mvp.py`):** Compiles 50 personalized mathematical PDFs in **4.60s** (~92 ms/doc) vs. **7.93s** in minimal LaTeX (**1.7x speedup**).

![Benchmark Result](benchmark_typst_vs_latex.png)
