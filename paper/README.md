# Paper kit

| Folder or file | Contents |
|---|---|
| `overleaf/` | The IEEE conference paper (`main.tex`, `references.bib`, `IEEEtran.cls`, `images/`), ready to zip and upload to Overleaf |
| `images/` | Every figure as a vector PDF and a 300-dpi PNG. Includes `fig05_dme_los` and `fig12_autoflight_states`, which are extra and not used in the 8-page paper. |
| `data/` | The datasets behind the figures and tables (JSON), computed by the simulator's own code |
| `MATH.md` | Every equation used, with hand-worked numerical examples that match the simulator |
| `scripts/data.export.ts` | Exports `data/*.json` by calling the simulator modules (ISA, VOR, DME, ILS, flight model, autopilot, journey, INS/GPS, scoring, performance) |
| `scripts/make_figures.py` | Builds `images/` from `data/` (matplotlib, IEEE column widths) |

## Regenerate everything
Run these from the repository root:
```bash
npx vitest run -c paper/vitest.paper.config.ts   # 1. datasets → paper/data/
python3 paper/scripts/make_figures.py            # 2. figures  → paper/images/
cp paper/images/fig0[1-9]*.pdf paper/images/fig1[01]*.pdf paper/overleaf/images/
cp paper/images/fig02_cockpit_ui.png paper/overleaf/images/
```
`fig02_cockpit_ui.png` is a screenshot of the running application.
