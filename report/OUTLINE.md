# Report outline: proposal for the group meeting, 16.12.2026

**Research question.** *To what extent is a global ingredient co-occurrence network organised around regional
cuisines versus universal functional roles, such as baking, and dietary categories?*
(Flavour profiles are dropped: we have no flavour-compound data.)

**Answer our results point to:** mainly regional, on top of a thin universal layer (baking, aromatic bases,
connector hubs); dietary categories hardly organise it. Before that can be claimed, the report shows that there
is organisation beyond ingredient popularity at all (methods step).

Sections follow the question, not the person. 7,000-8,500 words in total.

## Outline

| § | Section | Core claim (one per section) | Figure(s) | Owner (proposal) | Words |
|---|---|---|---|---|---|
| 1 | Introduction | The research question; why recipes form a network | – | Lucien | 500 |
| 2 | Data | Recipes, ingredients, labels (AI-made, checked on a sample); no duplicate detection; Japan supplies 15% of recipes; drafted in `dataset.tex` | – | Lucien | 600 |
| 3.1 | Methods: network and backbone | Projection; backbone = statistically validated network (Tumminello et al. 2011, course L12), Poisson, Bonferroni; unweighted, largest component; "average local clustering coefficient" | – | Jonas | 250 |
| 3.2 | Methods: null models | Configuration model and shuffled recipes; why the edge swap is not enough for recipes; only pairs with expected count >= 1 | – | Jonas | 150 |
| 3.3 | Methods: node level and substitution | Centralities (unweighted, on the backbone) and their agreement; role, name and fit scores | – | Lucien | 150 |
| 3.4 | Methods: communities and cuisines | Louvain, Leiden, label propagation, consensus, NMI; signature profiles, cuisine map, country-stratified expected counts | – | Roger | 250 |
| 4.1 | Structure beyond popularity | The full network is popularity (its disassortativity is structural); the backbone has structure; half recipe structure, half what cooks combine | real vs configuration vs shuffled | Jonas (+ Lucien) | 800 |
| 4.2 | Hubs | Which ingredients are central, and how centralities agree | centralities | Lucien | 600 |
| 4.3 | Regional: communities | 5 of ~7 communities are regional; NMI region > food group > diet | community map | Roger | 800 |
| 4.4 | Regional: cuisines | Signatures and cuisine map (a continuum); half the links come from mixing cuisines, yet the structure survives | cuisine map | Roger (+ Jonas) | 900 |
| 4.5 | Shared hubs and robustness | Thin universal layer: 2 functional communities, 54 near-universal links, connector hubs; hubs, not cuisines, hold the backbone together | attack curves / roles | Jonas (+ Roger) | 600 |
| 4.6 | Diets | Diet barely organises the network: same structure without meat, different dishes (NMI with diet lowest); ends with one sentence pointing to 4.7 for meat replacements | dish mix | Jonas (+ Roger) | 700 |
| 4.7 | Substitutes: what a network role can and cannot tell | Two independent tests agree: a network role describes the context an ingredient is cooked in, not what replaces it. All substitutions (Lucien): similar partners alone barely beat popularity and return companions (hit@10 9.8% vs 9.1%, 7,671 substitutions); name embeddings help (24.7%). Meat (Jonas, own paragraph and file): context-vector gain below popularity (0.54 vs 0.72), dish partners, tofu the exception. To complete a recipe, popularity-tempered co-occurrence works best (hit@10 48.9%); avoided pairs if finished | hit@k by method | Lucien (+ Jonas) | 600 |
| 5 | Discussion | Answer to the research question; limitations (US ground truth, AI labels, Japan share, no duplicate detection, one website per country) | – | Roger | 700 |

"(+ name)": the section also uses that person's results; they check those sentences. Methods 3.1-3.4 each in their own
file, written by whoever built the method; a method used in one analysis only gets one or two sentences before its result.

**Substitutes: one finding, told once (4.7).** Lucien's general test first, then Jonas's paragraph "The same holds for
meat" (in his own file, e.g. `substitutes_meat.tex`, included in 4.7), then the shared conclusion: two methods on two
sets of substitutions agree, which is stronger than either alone. Elsewhere only pointers: 4.6 ends with one sentence
pointing to 4.7; the discussion uses it in one sentence for the research question. Name the difference: popularity is a
strong baseline for meat (0.72, meat-free candidates only, percentile) and a weak one for all substitutions (9.1% hit@10,
all ingredients ranked), so only the conclusion is comparable, not the numbers.

Per person: Jonas 2,500, Roger 2,650, Lucien 2,450 words (7,600 in total).

## How we work

- **One file per section** in `report/src/` (`methods.tex`, `structure.tex`, ...); `main.tex` only holds `\input` lines.
  Everyone edits only their own files, on their own branch, so git merges without conflicts. One sentence per line
  makes diffs readable. `thesis.bib` is shared: only add entries.
- **Style sheet** `report/WRITING.md`: fixed terms (backbone, configuration model, "average local clustering
  coefficient"), British spelling, verdict sentence first, then numbers and the null model (as in the tutors'
  solutions), number format, citations.
- **Figures** are written by the notebooks straight into `report/figures/`, in one shared style (colours, font size).
- **Interpretation goes into the report**; notebooks are the evidence and stay lean. Every number in the report must
  appear in a notebook output or `FINDINGS.md`.
- **One editing pass at the end** by one person for a single voice; then each owner checks their section for content.
