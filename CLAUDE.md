# Global Culinary Topologies (HS26 Network Science)

Ingredient co-occurrence network analysis. Read `FINDINGS.md` for results so far and add yours there.

## Questions we work on
1. Global structure: which properties follow from ingredient popularity, which from how ingredients are combined?
2. Substitutes: ingredients that rarely co-occur but appear in the same contexts (lemon/lime).
3. Food taboos: an "anti-network" of pairs that significantly avoid each other.
4. Signature ingredients per country/region (e.g. French mirepoix: onion, carrot, celery).
5. Dietary profiles: structure and communities for vegetarian, vegan and omnivorous recipes.

## Data (`data.nosynch/`, git-ignored; fetch with `python download_data.py`)
- `ingredient_info.pkl`: one row per ingredient: `name`, `num_mentions`, `recipe_ids`, `diet`, `food_group`, `allergens`.
  `diet` is a property of the INGREDIENT. A recipe's diet (vegetarian, vegan) must be derived from its ingredients.
- `recipes.pkl`: recipe metadata (domain, country, region, language).
- `ingredients.pkl`: recipe -> ingredient mapping. `ingredient_graph.gml`: full network, weight = shared recipes.
- Notebooks in `analysis/` load with relative paths, e.g. `../data.nosynch/ingredient_info.pkl`.

## Conventions
- Shared code lives in the `library/` package (`from library import Cooccurrence, load_ingredient_info, ...`, see README).
  Reuse it, do not copy functions into notebooks; if you need a change, edit `library/` and say so in the PR,
  because everyone's results depend on it.
- Backbone: pair is kept if observed shared recipes are significantly above `n_i * n_j / R` (Poisson approximation,
  Bonferroni over all pairs, level 0.01). `Cooccurrence.significant_links(tail="under")` gives the anti-network.
  `drop_low_degree(G, min_degree)` removes low-degree nodes.
- Networks are unweighted and restricted to the largest connected component.
- Always compare against a null model; use several seeds for numbers you report. `randomise_ingredient_graphs` /
  `shuffled_cooccurrences` shuffle ingredients across recipes (keep recipe sizes and ingredient counts, so recipe
  cliques stay); on shuffled data compare backbones of equal size with `Cooccurrence.top_links(k)`. The configuration
  model (degree-preserving link swaps) is `library.configuration_model`; `Cooccurrence.adjacency(keep)` gives the
  sparse matrix that `library.measures` and `library.robustness` take.
- For subsets (country, diet) use `Cooccurrence(info, recipe_subset=...)` and compare against a size-matched random
  subsample of all recipes, otherwise differences may just be sample size.
- Recipe diet: `recipe_diets(info)` labels every recipe vegan / vegetarian / pescatarian / omnivore by its most permissive
  ingredient; `diet_subset(info, "vegetarian")` gives the recipe ids (vegan included by default). Recipes with an
  ingredient of unknown diet (broth, bouillon, ...) are left out of the strict diets unless they already contain meat.
- Known pitfalls: every recipe is a clique, which inflates clustering by construction; rare ingredients have expected
  counts below 1, so tests on them are meaningless (apply a minimum recipe count).

## Working together
- One branch per person/question (`<name>_<topic>`), one notebook per question. Do not edit someone else's notebook.
- Commit notebooks with their outputs (plots and tables are the results). Re-run the notebook top to bottom before committing so the outputs match the code. Each person edits only their own notebook, which avoids merge conflicts.
- Put heavy results in small CSVs under `analysis/results/`, and a short summary with caveats in `FINDINGS.md`.
- Before merging, have another Claude/person review the branch (`/code-review`).
- Notebook style: short markdown question per section, small code cells, a findings table at the end.
