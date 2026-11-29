"""Build every sheet from model.py, merge into one set."""
import subprocess, pathlib
import os
import s_analysis, s_site, s_unit, s_block, s_roof, s_sections, s_elev, s_persp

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
    ("A-10_perspectives_unit.pdf", s_persp.sheet_a10),
    ("A-11_perspectives_shared.pdf", s_persp.sheet_a11),
]
# case studies need the downloaded photographs (assets/, not in the repo)
if os.path.isdir("assets/ka") and os.path.isdir("assets/ng"):
    import s_cases
    SHEETS += [("C-01_case_study_local.pdf", s_cases.sheet_c01),
               ("C-02_case_study_foreign.pdf", s_cases.sheet_c02)]
files = []
for name, fn in SHEETS:
    p = OUT / name
    fn(str(p))
    files.append(str(p))
    print("built", p)
subprocess.run(["pdfunite", *[f for f in files if "/C-" not in f], str(OUT / "ARC201_drawing_set.pdf")], check=True)
print("merged ->", OUT / "ARC201_drawing_set.pdf")
if any("/C-" in f for f in files):
    subprocess.run(["pdfunite", *files, str(OUT / "ARC201_full_set_with_case_studies.pdf")], check=True)
    print("merged ->", OUT / "ARC201_full_set_with_case_studies.pdf")
