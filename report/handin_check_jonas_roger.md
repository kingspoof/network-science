# Hand-in check: open points for Jonas and Roger

30 Dec 2026. Lucien had Claude Code check every number in `report/src/*.tex` against the notebook outputs (branch
`lucien-documentation`; the outputs the report uses are the same as on main). Nothing in your files was changed.
Please fix or decide the points below; line numbers are as of today.

## Everyone

- [ ] **Abstract**: `abstract.tex` is still the placeholder "in here goes the abstract", which prints in the PDF.
- [ ] **AI declaration** (`declarationofai.tex`): send Lucien exactly how you used AI. The current text says Claude Code
  was only used to double-check results, but `methods_network`, `methods_nulls`, `structure`, `universal_roles` and
  `diets` say "drafted with Claude" in their header comments, so the declaration has to cover that.
- [ ] **Who did what** (`whodidwhat.tex`): check your rows. Jonas's row lists the "meat paragraph in §4.7", which does
  not exist yet.
- [ ] **Bibliography**: the EU allergen URL runs about 4.9 cm into the margin. Proposed fix: `\usepackage{xurl}` in
  `main.tex` (shared file, so agree first).

## Jonas

- [ ] **Meat paragraph in §4.7** (`substitutions.tex:60`): only the heading "The same holds for meat." and placeholder
  comments exist, so the heading prints with nothing under it. It is on no branch (checked 30 Dec).
  Current numbers in `meat_replacements.ipynb`: context-vector gain 0.54 [0.46, 0.62] against popularity 0.72
  [0.68, 0.76], as in your entry at `FINDINGS.md:608–609`. The older 0.53 against 0.71 is still in the placeholder
  bullet (`substitutions.tex:63`), in your note at `FINDINGS.md:336–337` and in `report/OUTLINE.md:39`.
  "C reciprocal rank" (0.71) is level with popularity (0.72), so "worse than popularity" is clear only for C gain.
  If the paragraph does not come, the heading goes, and so do `discussion.tex:36` ("and for meat they are worse") and
  `whodidwhat.tex:52`.
- [ ] **`methods_network.tex:32` "about 0.19"**: not printed in any notebook (read off the breakdown figure). Recomputed
  from the curve: the largest component is still 11% of the network at 0.19 and 1.6% at 0.20, so "about 0.20" fits
  better (or print the value in `breakdown.ipynb`). The comment on that line still says "Figure 2a"; the breakdown
  figure is Figure 5 now.
- [ ] **Stale TODO** `methods_network.tex:23` ("\ref to Roger's methods once labelled"): the `\ref` is there, the
  comment can go.
- [ ] **Cleanup commit 6906f27** on `lucien-documentation` (not on main yet, commit message "trim notebook text,
  comments and unused code") also touches seven of your notebooks: backbone_checks, breakdown, diets,
  global_structure, labels, meat_companions, meat_replacements. Same cells, shorter code, identical outputs. Please
  look at the diff before it goes to main.

## Roger

- [ ] **`cuisines.tex:33` "Two clusters cross regions"**: 6 of the 11 clusters span more than one region (signatures
  cell 44; regions from `site_region`):
  - 1: Spain, Portugal + 13 Latin American countries
  - 2: 13 European countries (Germany, the Nordics, the Netherlands, Belgium, …) + Canada
  - 4: Italy, France, Greece, Albania + Israel, Algeria
  - 6: United States, Cameroon, Nigeria, Trinidad and Tobago
  - 9: South Africa, United Kingdom, Australia
  - 11: Philippines, China

  Line 31 itself has Spain and Portugal joining Latin America. If you mean the two English-language clusters (6 and 9),
  say "two of them".
- [ ] **`cuisines.tex:31` "mainland and maritime Southeast Asia"** reads as two clusters but is one (Indonesia, Vietnam,
  Malaysia, Thailand); the Philippines join China.
- [ ] **`cuisines.tex:25–26`**: the medians 0.34 / 0.12 / 0.50 / 0.25 use 1,000 recipes per country for 60 countries
  (signatures §3, as your comment says), while §3.4 only describes the 500-recipe profiles of 69 countries. One line in
  §3.4 or here.
- [ ] **Figure cells run separately**: `communities.ipynb` cell 50 and `signatures.ipynb` cell 46 have no execution
  count. The outputs are there, but the convention is a top-to-bottom re-run before committing.
- [ ] **`discussion.tex:36`** "and for meat they are worse" depends on Jonas's paragraph (see above); the comment there
  already has the current 0.54 against 0.72.

## Checked and fine

- Table 1 (structure) and Table 2 (diets): every cell matches global_structure, backbone_checks and diets.
- All other numbers in methods_network, methods_nulls, methods_communities, structure, communities, cuisines,
  universal_roles, diets and discussion appear in a notebook output (global_structure, backbone_checks, breakdown,
  communities, signatures, links_fusion, diets, results CSVs).
- Numbers quoted in more than one section agree everywhere. The one exception, 1,173 (§3.4) against 1,158 (§4.7), is
  Lucien's to clarify.
