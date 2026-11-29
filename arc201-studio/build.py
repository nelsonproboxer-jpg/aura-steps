"""Build every sheet from model.py, merge into one set, and make previews."""
import subprocess, pathlib
import s_analysis, s_unit

OUT = pathlib.Path("out")
OUT.mkdir(exist_ok=True)
SHEETS = [
    ("A-01_site_analysis_1.pdf", s_analysis.sheet_a01),
    ("A-02_site_analysis_2.pdf", s_analysis.sheet_a02),
    ("A-04_typical_unit.pdf", s_unit.build),
]
files = []
for name, fn in SHEETS:
    p = OUT / name
    fn(str(p))
    files.append(str(p))
    print("built", p)
subprocess.run(["pdfunite", *files, str(OUT / "ARC201_drawing_set.pdf")], check=True)
print("merged ->", OUT / "ARC201_drawing_set.pdf")
