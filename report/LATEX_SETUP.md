# LaTeX setup for the report

How the report is built on Jonas's machine (Windows 11). Teammates on other systems can use any TeX distribution that provides `latexmk`.

## Tools

| Part | What | Notes |
|---|---|---|
| TeX distribution | MiKTeX 25.12 (per-user install) | Provides `pdflatex`, `xelatex`, `lualatex`, `latexmk`, `bibtex`, `biber`, `chktex`, `latexindent`. All on PATH. |
| Perl | Strawberry Perl | `latexmk` is a Perl script and needs it. |
| Editor | VS Code + LaTeX Workshop (`james-yu.latex-workshop` 10.20.1) | Builds, PDF preview, SyncTeX, autocomplete, errors in the Problems panel. |

Not installed: `texlab` (language server), `tectonic`, and a spell checker (LTeX / Code Spell Checker). LaTeX Workshop does not check prose.

No `.vscode/` folder in the repo and no LaTeX entries in the user `settings.json`, so LaTeX Workshop runs on its defaults: saving a `.tex` file triggers a `latexmk` build, and the PDF opens in a VS Code tab.

## Layout of `report/`

```
report/
  main.tex                  root file, the only one you build
  Resources/
    netsci-project.cls      course document class (do not edit)
    uzh_logo_d_pos.pdf
    apparatus.png
  src/                      the actual text, one file per section
    abstract.tex
    introduction.tex
    dataset.tex
    whodidwhat.tex
    declarationofai.tex
  figures/                  PDF plots exported from the analysis notebooks
```

- `main.tex` uses `\documentclass{Resources/netsci-project}` and pulls in each section with `\input{src/...}`. Write in `src/`, not in `main.tex`.
- To add a section: create `src/<name>.tex` and add `\input{src/<name>}` in `main.tex`.
- The natbib and `plainnat` bibliography block in `main.tex` is marked "DO NOT CHANGE".
- Figures are included from `figures/`, for example `\includegraphics{figures/graph_comparison.pdf}`. The class loads `graphicx`.

## Building

In VS Code: open `report/main.tex` and save, or use the TEX sidebar and choose "Build LaTeX project". Open the PDF with "View LaTeX PDF". Ctrl+click in the PDF jumps to the source line (SyncTeX).

From a terminal (same result):

```
cd report
latexmk -pdf -interaction=nonstopmode main.tex
```

Clean up build files with `latexmk -c` (keeps the PDF) or `latexmk -C` (removes it too).

## Known issues

- **Bibliography:** `report/thesis.bib` holds the references (one entry so far, Ahn et al. 2011, flavor network). Cite with `\citep{key}` or `\citet{key}`. Nothing in `src/` cites it yet, so with no `\cite` the bibliography stays empty and bibtex may complain. A separate minimal natbib document builds and resolves `\citep{ahn2011flavor}` with this file.
- **Fresh MiKTeX needs `sttools`.** The course class loads `flushend.sty`, which comes from the `sttools` package. Without it, `main.tex` stops with `File 'flushend.sty' not found`. On this machine the package list was stale, so `mpm --install` said "unknown package". Fix: `miktex packages update-package-database`, then `miktex packages install sttools` (done, the build now works). `chngpage`, `crop`, `lipsum` and the rest were already present.
- **bibtex reports "I found no \citation commands"** until `src/` contains a `\citep{...}` or `\citet{...}`. This is harmless for the PDF, but `latexmk` may count it as an error on the first pass.
- **Build output is not git-ignored.** `.gitignore` has no LaTeX entries, so `.aux`, `.log`, `.bbl`, `.blg`, `.out`, `.synctex.gz` and `main.pdf` will show up in `git status` after the first build. Either add them to `.gitignore` or decide to commit `main.pdf` on purpose.
- **Package auto-install is not on.** The `flushend.sty` failure above shows MiKTeX did not fetch the package by itself. In the MiKTeX console, set "Install missing packages on-the-fly" to "Yes", or install packages by hand.
- **Build status:** `latexmk -pdf main.tex` completes and produces `main.pdf` (checked with the output directed to a temp folder). The title/author line gives "Overfull \hbox" warnings from the three long author names. The build has not been tried from inside VS Code.
