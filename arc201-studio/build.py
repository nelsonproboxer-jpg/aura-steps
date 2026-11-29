"""Build every sheet from model.py, merge into one set."""
import subprocess, pathlib
import s_analysis, s_site, s_unit, s_block, s_roof, s_sections, s_elev

OUT = pathlib.Path("out")
OUT.mkdir(exist_ok=True)
SHEETS = [
    ("A-01_site_analysis_1.pdf", s_analysis.sheet_a01),
    ("A-02_site_analysis_2.pdf", s_analysis.sheet_a02),
    ("A-03_site_plan.pdf", s_site.build),
    ("A-04_typical_unit.pdf", s_unit.build),
    ("A-05_block_plan.pdf", s_block.build),
    ("A-06_roof_plan.pdf", s_roof.build),
    ("A-07_sections.pdf", s_sections.build),
    ("A-08_elevations_S_N.pdf", s_elev.sheet_a08),
    ("A-09_elevations_E_W.pdf", s_elev.sheet_a09),
]
files = []
for name, fn in SHEETS:
    p = OUT / name
    fn(str(p))
    files.append(str(p))
    print("built", p)
subprocess.run(["pdfunite", *files, str(OUT / "ARC201_drawing_set.pdf")], check=True)
print("merged ->", OUT / "ARC201_drawing_set.pdf")
