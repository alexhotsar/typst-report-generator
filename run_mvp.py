import json
import os
import subprocess
import time
import random
import shutil
import matplotlib.pyplot as plt

os.makedirs("data", exist_ok=True)
os.makedirs("out_typst", exist_ok=True)
os.makedirs("out_latex", exist_ok=True)

NUM_DOCS = 50
subjects = ["Mathematical Analysis", "Linear Algebra", "Discrete Math", "Algorithms", "Technical English"]
formulas = [
    (r"integral_0^infinity e^(-x^2) dif x = sqrt(pi)/2", r"\int_0^\infty e^{-x^2} dx = \frac{\sqrt{\pi}}{2}"),
    (r"sum_(n=1)^infinity 1/n^2 = pi^2/6", r"\sum_{n=1}^\infty \frac{1}{n^2} = \frac{\pi^2}{6}"),
    (r"lim_(n -> infinity) (1 + 1/n)^n = e", r"\lim_{n \to \infty} \left(1 + \frac{1}{n}\right)^n = e")
]

# 1. Генерируем 50 JSON-файлов
dataset = []
for i in range(NUM_DOCS):
    typ_f, tex_f = random.choice(formulas)
    grades = [{"subject": s, "score": random.randint(65, 100)} for s in subjects]
    payload = {"student_name": f"Student {i+1}", "group": "211", "formula": typ_f, "grades": grades}
    with open(f"data/doc_{i}.json", "w", encoding="utf-8") as f:
        json.dump(payload, f)
    dataset.append((payload, tex_f))

# 2. Замер Typst
t0 = time.perf_counter()
for i in range(NUM_DOCS):
    subprocess.run(
        ["typst", "compile", "report.typ", f"out_typst/rep_{i}.pdf", "--input", f"file=data/doc_{i}.json"],
        check=True
    )
typst_time = time.perf_counter() - t0
print(f"Typst finished {NUM_DOCS} PDFs in {typst_time:.2f}s")

# 3. Замер LaTeX (pdflatex)
if not shutil.which("pdflatex"):
    os.environ["PATH"] += os.pathsep + r"C:\TinyTeX\bin\windows"

tex_template = r"""\documentclass{article}
\usepackage{amsmath}
\begin{document}
\begin{center}
    {\Large \textbf{Academic Performance \& Analytics Report}} \\
    {\small Automated Generation Pipeline $\bullet$ Faculty of Mechanics and Mathematics}
\end{center}
\vspace{1em}
\noindent\textbf{Student:} %s \hfill \textbf{Assigned Equation:} $%s$ \\
\textbf{Group:} %s
\vspace{1em}

\noindent\begin{tabular}{|l|c|}
\hline
\textbf{Course} & \textbf{Score} \\ \hline
%s
\end{tabular}
\vspace{1em}

\noindent\textbf{Final Weighted Average:} %.2f / 100
\end{document}
"""

t0 = time.perf_counter()
for i, (d, tex_f) in enumerate(dataset):
    rows = "\n".join([f"{g['subject']} & {g['score']} \\\\ \\hline" for g in d["grades"]])
    avg = sum(g["score"] for g in d["grades"]) / len(d["grades"])
    tex_code = tex_template % (d["student_name"], tex_f, d["group"], rows, avg)
    
    tex_filename = f"rep_{i}.tex"
    with open(os.path.join("out_latex", tex_filename), "w", encoding="utf-8") as f:
        f.write(tex_code)
        
    res = subprocess.run(
        ["pdflatex", "-interaction=nonstopmode", tex_filename],
        cwd="out_latex",
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True
    )
    if res.returncode != 0:
        print("LaTeX Error Output:\n", res.stdout[-600:])
        raise RuntimeError("pdflatex failed")

latex_time = time.perf_counter() - t0
speedup = latex_time / typst_time
print(f"LaTeX finished {NUM_DOCS} PDFs in {latex_time:.2f}s (Typst is {speedup:.1f}x faster!)")

# 4. Строим финальный график
plt.figure(figsize=(6.5, 4.2))
bars = plt.bar(
    ["Typst (Rust Engine)", "LaTeX (pdfTeX)"],
    [typst_time, latex_time],
    color=["#1b8a7d", "#d9534f"],
    width=0.5
)
plt.ylabel("Total Compilation Time (seconds)")
plt.title(f"Batch Generation of {NUM_DOCS} Mathematical PDF Reports\n(Typst is {speedup:.1f}x Faster)")
plt.ylim(0, max(typst_time, latex_time) * 1.18)

for bar in bars:
    yval = bar.get_height()
    plt.text(bar.get_x() + bar.get_width()/2, yval + 0.3, f"{yval:.2f}s", ha="center", fontweight="bold", fontsize=11)

plt.tight_layout()
plt.savefig("benchmark_typst_vs_latex.png", dpi=200)
print("Saved benchmark_typst_vs_latex.png")
