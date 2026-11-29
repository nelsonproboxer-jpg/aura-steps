"""Build every sheet from model.py and merge the submission set in order.

    python3 scene_export.py && python3 massing_export.py   # 3D scenes (only if the model changed)
    (cd render && node render.js <view> <w> <h> <out.png>)  # renders, see README
    python3 build.py                                        # all PDFs
"""
import os, subprocess, pathlib
import s_analysis, s_site, s_unit, s_block, s_roof, s_sections, s_elev, s_persp
import s_prelim, s_dev, s_model

OUT = pathlib.Path("out")
OUT.mkdir(exist_ok=True)
ORDER = []          # (filename, builder) in submission order


def add(name, fn):
    ORDER.append((name, fn))


add("P-01_cover.pdf", s_prelim.p01)
add("P-02_brief_compliance.pdf", s_prelim.p02)
HAVE_PHOTOS = os.path.isdir("assets/ka") and os.path.isdir("assets/ng")
if HAVE_PHOTOS:   # case studies need the downloaded photographs (assets/, not in the public repo)
    import s_cases
    add("C-01_case_study_local.pdf", s_cases.sheet_c01)
    add("C-02_case_study_foreign.pdf", s_cases.sheet_c02)
add("A-01_site_analysis_1.pdf", s_analysis.sheet_a01)
add("A-02_site_analysis_2.pdf", s_analysis.sheet_a02)
add("D-01_massing.pdf", s_dev.d01)
add("A-03_site_plan.pdf", s_site.build)
add("D-02_unit_typology.pdf", s_dev.d02)
add("A-04_typical_unit.pdf", s_unit.build)
add("A-05_block_plan.pdf", s_block.build)
add("A-06_roof_plan.pdf", s_roof.build)
add("A-07_sections.pdf", s_sections.build)
add("A-08_elevations_S_N.pdf", s_elev.sheet_a08)
add("A-09_elevations_E_W.pdf", s_elev.sheet_a09)
add("A-10_perspectives_unit.pdf", s_persp.sheet_a10)
add("A-11_perspectives_shared.pdf", s_persp.sheet_a11)
add("M-01_model_base.pdf", s_model.m01)
for num, title, page in s_model.cut_sheets():
    add(f"{num}_model_cut.pdf", (lambda n, t, pg: (lambda p: s_model.draw_cut_sheet(p, n, t, pg)))(num, title, page))

files = []
for name, fn in ORDER:
    p = str(OUT / name)
    fn(p)
    files.append(p)
    print("built", p)
public = [f for f in files if "/C-" not in f]
subprocess.run(["pdfunite", *public, str(OUT / "ARC201_drawing_set.pdf")], check=True)
print("merged ->", OUT / "ARC201_drawing_set.pdf", f"({len(public)} sheets)")
if HAVE_PHOTOS:
    subprocess.run(["pdfunite", *files, str(OUT / "ARC201_full_set_with_case_studies.pdf")], check=True)
    print("merged ->", OUT / "ARC201_full_set_with_case_studies.pdf", f"({len(files)} sheets)")
