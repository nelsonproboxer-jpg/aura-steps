# ARC 201 — N.U.N. Studio Apartments, Abuja (drawing set generator)

Every sheet is generated from one model file, `model.py` (grid, walls, openings,
levels, roof, furniture, site works). Change a number there and rebuild: plans,
sections, elevations, roof plan, perspectives and model templates all update together.

## Rebuild
```
pip install reportlab shapely pillow
python3 scene_export.py && python3 massing_export.py      # 3D scenes for renders
cd render && npm install && node render.js living 5400 3038 ../out/renders/living_raw.png; cd ..
python3 build.py                                          # all A3 PDFs + merged set
```
`build.py` writes `out/ARC201_drawing_set.pdf` (19 sheets). Case-study sheets C-01/C-02
need the precedent photographs in `assets/` (not stored here: the repository is public
and the photos belong to their photographers).

## Sheets
P-01 cover · P-02 brief + compliance · C-01/C-02 case studies · A-01/A-02 site analysis ·
D-01 massing · A-03 site plan 1:100 · D-02 unit typology · A-04 unit 1:50 · A-05 block 1:100 ·
A-06 roof · A-07 sections · A-08/A-09 elevations · A-10/A-11 interior perspectives ·
M-01…M-04 physical model 1:100 templates.
