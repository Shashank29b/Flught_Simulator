# SkyNav Sim: IEEE paper (Overleaf project)

## Upload to Overleaf
1. Go to overleaf.com and click **New Project → Upload Project**. Choose the zip file.
2. Open **Menu**. Set **Compiler: pdfLaTeX** and **Main document: main.tex**.
3. Click **Recompile**. The paper is 8 pages in IEEE conference format.
4. Share it with your co-author: **Share → add their e-mail (Can edit)**.

## What to edit before submitting
| Where in `main.tex` | What |
|---|---|
| `\author{...}` (marked `% EDIT`) | Real author names, department, institution, city and e-mail |
| `\section*{Acknowledgment}` (marked `% EDIT`) | Supervisor, department or lab, or delete it |
| Title | Shorten it if the conference has a length limit |
| `references.bib` | Check the access dates of the website references |

## Files
- `main.tex`: the paper
- `references.bib`: references (BibTeX, IEEE style through `IEEEtran.bst`, which is built into Overleaf)
- `IEEEtran.cls`: the IEEE class file, from the official template
- `images/`: figures. These are vector PDFs, except the cockpit screenshot (PNG).

The figures and every number in the paper were produced by the simulator's own code. To regenerate them, see `paper/README.md` in the GitHub repository.
