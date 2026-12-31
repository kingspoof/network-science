# Hand-in check: Lucien

30 Dec 2026, branch `lucien-documentation`. Every number in `report/src/*.tex` was checked against the notebook
outputs. The points for Jonas and Roger are in `handin_check_jonas_roger.md`.

## 1. Fixed today (uncommitted, please review)

| Where | Change | Why |
|---|---|---|
| `introduction.tex:3` | "millions of recipes" → "about a million recipes" | 936,212 recipes (was on your open-points list) |
| `dataset.tex:16` | "1.5% … have no country and form the region Global" → "1.3%" | Global = 12,496 recipes: kitchenstories.com 10,823, whats4eats.com 842, internationalcuisine.com 831. The 1.5% were all 14,076 recipes without a country, but 1,580 of them keep their site's region (goya.com 888 Latin America, afrifoodnetwork.com 612 Sub-Saharan Africa, plantbasedarab.com 80 Middle East & North Africa). To keep "1.5% have no country" instead, add where those 1,580 go. |
| `dataset.tex:69` | "more than 98%" → "more than 96%" | The 200 are 100 uniform and 100 recipe-weighted draws. A share of *ingredients* rests on the uniform half: 0/100 wrong, 95% CI 0–3.6% (dataset_stats, label check table). The 1.8% pools both halves. |
| `hubs.tex:15` | 75% → 76% | sugar's betweenness: sweet–East Asia 0.458 + sweet–Southeast Asia 0.304 (hubs.ipynb) |
| `hubs.tex:65` (Fig. 2) | "(mean of 3 seeds)" → "(mean of 3 seeds; 5 for the backbone)" | `SEEDS = 5` for the backbone, `CONFIG_SEEDS = 3` for the restricted backbone and the shuffled recipes |
| `substitutions.tex:80` and bullet `:88` | 3.0% → 3.1% of pairs avoided | 20,433 / 669,903 = 0.0305 |
| `FINDINGS.md:275`, `analysis/anti_network.ipynb` (findings table) | 3.0% → 3.1% | same; markdown only, outputs unchanged, no re-run needed |
| `FINDINGS.md:328` | Jonas's popularity 0.71 → 0.72 | meat_replacements.ipynb now gives 0.721 |
| comments `dataset.tex:27`, `introduction.tex:19` | sources added | the Global counts above; your Ahn et al. TODO is done: arXiv:1111.6074 says "56,498 recipes provided by two American repositories (epicurious.com and allrecipes.com) … a Korean repository (menupan.com)", so "about 56,000 recipes of three websites" is right |

Clean build after the fixes (in a copy outside iCloud): 17 pages, no undefined references or citations.

## 2. Wording in your sections (the numbers are right, the sentence is not)

**§1 Introduction**
- [ ] `:7` "Every result is therefore compared to two different null models": the notebooks behind §4.7 (substitution,
  substitution_checks, anti_network) never build a configuration model; they compare with shuffled recipes and a
  popularity baseline. Fits your open point to frame "follows popularity" as the obstacle, not a finding.

**§2 Data**
- [ ] `:69` the sample comes from the 5,922 ingredients in at least 30 recipes (99.4% of mentions), but the conclusion
  speaks of all ingredients ("of these ingredients" would match). You could also say that the 96% rests on the
  100 uniform draws; the 100 weighted draws give the same bound for ingredient mentions.
- [ ] spelling mix: labeled / labelled, normalize / normalised (last pass)

**§4.2 Hubs**
- [ ] `:56` "hence we only use 3 seeds": right for the restricted backbone and the shuffled recipes, but the std 0.001
  comes from the backbone's 5 seeds. It is the sentence on your rewrite list; say which model each number belongs to.
- [ ] `:65` caption (a) "the 16 best-ranked ingredients": the panel shows every ingredient in some measure's top 8
  (16 in total), ordered by mean rank.

**§4.7 Substitutes**
- [ ] `:10` 98.5% and 31% come from 2,000 random recipes (substitution_checks §1), 61% and 82% from the 7,671
  Recipe1MSubs test examples (§3); the sentence reads as one sample. Your own point too: "do not help" is stronger
  than 82% and 61% allow.
- [ ] `:25`, `:28` "3.8 points" and "+3.0": these are the exact differences (bootstrap −0.038 [−0.048, −0.027] and
  +0.030 [+0.020, +0.041]). Table 3 rounds each hit@10 first (.247, .210, .278), so a reader subtracting gets 3.7
  and 3.1. Give the intervals (they are in your bullets) or say in the caption that differences are computed before
  rounding.
- [ ] `:79` "1,158 ingredients in at least 500 recipes" against 1,173 in §3.4 (`methods_communities.tex:20`): the
  avoided-pairs test counts only the 922,136 recipes with a known country. Say so.
- [ ] `:81` "One of the largest splits … baking and savoury cooking": powdered sugar, vanilla extract and cocoa powder
  are ranked by avoided partners *within countries* (512, 474, 407; anti_network cell 14), which `:79–80` define as
  repulsive combinations, not cuisine splits.
- [ ] `:78` "chicken and vanilla": the measured pair is chicken and vanilla extract (3 shared recipes, 767 expected
  within countries).
- [ ] `:68`, `:72` "PPMI" → "PPMI fit" (as in your bullets)
- [ ] `:95` "would be expected" → "could"
- [ ] `:60–65` the heading "The same holds for meat." prints with nothing under it; Jonas's paragraph is on no branch
  (checked 30 Dec). If it doesn't come: delete heading and placeholder, tell Roger (`discussion.tex:36` "and for meat
  they are worse"), and fix `whodidwhat.tex:52`.

**Rewrite in your own words (your list, still in the text)**
- [ ] `introduction.tex:10` "An ingredient's role in the graph furthermore describes the context …"
- [ ] `dataset.tex:66–69` the label-check paragraph
- [ ] `methods_node.tex:47` "For both tasks, the settings … are chosen on separate validation data …"
- [ ] `hubs.tex:56` the caveat on seeds (std 0.001)
- [ ] `substitutions.tex:75` "the network answers well what belongs in a recipe …"

**Other open points from your notes**
- [ ] `introduction.tex:7` "We have found that the co-occurrence network broadly follows the popularity …" → the
  obstacle, not a result
- [ ] `introduction.tex:8` "finally considering" → "finally"; `:10` "extensions" → "completing" (as in 4.7)
- [ ] §2, worth a sentence each (now only in comments): the website effect (`:59`, the country effect is about three
  times the website effect), the DeepL check of 100 lines (`:50`), the pointer to the prompts appendix (`:44`)

## 3. Blocking for hand-in (you coordinate)

- [ ] **Abstract** (team): `abstract.tex` still says "in here goes the abstract".
- [ ] **AI declaration** (`declarationofai.tex:6`): the typo fixes ("refinedments", "grammer") are not in the file any
  more. "OpenAI's ChatGPT Astra": OpenAI's browser is ChatGPT Atlas (Astra is a Google project), please check. The text
  says Claude Code was used only to double-check results, but five of Jonas's files say "drafted with Claude"
  (methods_network, methods_nulls, structure, universal_roles, diets), and your notes list more (bullets and sentence
  plans, wording fixes, the contributions table and title, analyses, 42 of 63 crawler commits). Waiting for Jonas and
  Roger.
- [ ] **Prompts appendix** (`app:prompts`): the three Gemini prompts (crawler: `gemini.py`, `ingredients.py`
  NAMES_PROMPT, `classify.py`). So far only referenced in comments, so there is no broken reference.
- [ ] **Bibliography**: the EU allergen URL runs 138.5 pt (about 4.9 cm) into the margin. Fix: `\usepackage{xurl}` in
  `main.tex` (shared file, team call).
- [ ] **Build**: `report/main.bbl` is 0 bytes, so `report/main.pdf` shows every citation as "?". Build in a copy
  outside the iCloud Desktop (that works).

## 4. Git

- Uncommitted: the fixes in section 1 and these two files. Nothing committed or pushed.
- `analysis/results/~$label_check_human.xlsx` is Excel's lock file (from 28 Dec): don't commit it. Close the workbook
  in Excel; if the lock file is still there afterwards, delete it.
- `lucien-documentation` is 1 commit ahead of origin/main: 6906f27 "cleanup for hand-in" (pushed, no PR). It also trims
  seven of Jonas's notebooks (backbone_checks, breakdown, diets, global_structure, labels, meat_companions,
  meat_replacements): same cells, shorter code, identical outputs. Get Jonas's OK before merging (CLAUDE.md: don't
  edit someone else's notebook).
- PR #18 (`lucien-substitution-benchmark`) is still open.
- Local `main` is 18 commits behind origin/main.

## 5. Checked and fine

Every other number in §1, §2, §3.3, §4.2 and §4.7 (Table 3 and Figures 2 and 7 included) appears in a notebook output:
dataset_stats, conversion, the crawler's `config.toml`, hubs, substitution, substitution_checks, anti_network. Numbers
you share with other sections are quoted the same everywhere, except 1,158 / 1,173 above.
