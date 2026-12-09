# Findings

One section per analysis. State the result, the numbers, the comparison it was made against, and the caveats.
Owner and notebook in the heading so others know where to look.

## Work split

| Person | Core task (from the project plan) | Added from the idea backlog |
|---|---|---|
| Jonas | Global structure (2.4 + 2.5): degree distribution, small-world tests, assortativity, percolation and robustness | Dietary profiles, diet-transition cost, allergen removal as an attack (reuses the robustness code), bipartite null model for the clustering gap |
| Lucien | Node level (2.1 + 2.3): centralities (degree, betweenness, eigenvector, closeness, PageRank), weighted vs unweighted rankings, local clustering and closed triads (flavour bases) | Anti-network / taboos, substitutes, most over-represented and avoided pairs |
| Roger | Mesoscale (2.2): community detection (Louvain, Label Propagation), stability across runs, NMI/ARI against region, diet and dish category | Signature ingredients, cuisine similarity map, universal vs local links, fusion recipes |

Agreements and dependencies:
- Community detection is Roger's only. Jonas uses Roger's communities to explain the early breakdown of the backbone, so that step comes last.
- Roger and Jonas both need vegetarian/vegan recipe subsets. Write the helper once in `library/` and share it (`Cooccurrence(info, recipe_subset=...)` already takes the recipe ids).
- Roger decides the minimum recipe count per country before a regional backbone is trusted.
- Lucien and Jonas check that their clustering coefficients agree on the full network before comparing numbers.
- If Roger falls behind, hand the cuisine similarity map and universal vs local links to Lucien (lightest load).
- Quick checks (domain bias, recipe subsampling) go to whoever finishes first.
- Start with a short joint session: the subset helper, the minimum recipe count, and the `analysis/results/` file format.

## Global structure (`analysis/global_structure.ipynb`)

Networks: full (8,612 nodes, 1,748,421 links, mean degree 406) and backbone (6,516 nodes, 84,089 links, mean degree 26;
4.8% of pairs pass the test). Null model: configuration model, 3 seeds.

| | full | backbone |
|---|---|---|
| clustering (real / configuration) | 0.73 / 0.66 | 0.53 / 0.13 |
| path length | 1.95 / 1.95 | 3.15 / 2.96 |
| assortativity | -0.36 / -0.36 | -0.23 / -0.13 |
| breakdown, degree attack | 0.62 / 0.63 | 0.15 / 0.20 |

- Full network is explained by popularity (degrees) alone.
- Backbone has structure beyond degrees: ~4x clustering, disassortative, breaks down earlier under targeted attack.
  Both networks resist random failure (backbone 0.91).
- Hubs change: water, salt, sugar in the full network; garlic, onion, scallion, ginger, soy sauce in the backbone.
- Degree tails are heavy but log-normal beats power law in both; in the backbone power law vs exponential is undecided.
- Robust to stricter level (1e-6) and recipe-length correction; without multiple-testing correction attack result vanishes (0.62 / 0.64).
- Backbone with only nodes of degree >= 50: 835 nodes, 35,176 links, all connected.
  Clustering 0.49, path length 2.01, assortativity -0.10 (null comparison not yet reported).

Caveats: recipe cliques inflate clustering (need a bipartite null model); backbone loses ~25% of ingredients, mostly rare;
only 3 null samples; no goodness-of-fit test for the power law.

## Anti-network / taboos (owner: Lucien)
_Not started._ Use `significant_links(..., tail="under")`; restrict to ingredients above a recipe-count threshold.

## Substitutes (owner: Lucien)
_Not started._ Idea: high neighbourhood overlap in the full network but low direct co-occurrence; check against `food_group`.

## Signature ingredients (owner: Roger)
_Not started._ Idea: per-country over-representation, plus per-region backbones to look for onion/carrot/celery-type triangles.

## Dietary profiles (owner: Jonas)
_Not started._ Derive recipe diet from ingredient `diet`; compare against size-matched random subsamples.

## Idea backlog (not started; claim one by putting your name next to it)

**Surprising pairs and ingredients**
- Most over-represented and most avoided pairs (observed / expected shared recipes).
- Popular but isolated (many recipes, low backbone degree) vs niche but well connected (few recipes, high degree).
- Residual of backbone degree vs recipe count: which ingredients are more versatile than their popularity suggests.

**Structure of the backbone**
- Community detection (Louvain/Leiden): do communities match cuisines, food groups, or something unexpected? Tests the "groups held together by hubs" explanation for the early breakdown.
- Bridge ingredients: betweenness and participation across communities.
- Which nodes go first under degree attack, and what detaches.
- Why the backbone is disassortative: who do low-degree nodes attach to (k_nn(k) plot)?
- Core (degree >= 50) vs full backbone, each against the configuration model.

**Across cuisines**
- Cuisine similarity map: one backbone or over-representation profile per country, cluster them. Geography, history, or surprises?
- Universal vs local links: in how many countries is each backbone link significant?
- Cuisine diversity: entropy of ingredient use, share of recipes covered by the top 20 ingredients.
- Fusion recipes: recipes mixing signature ingredients of two or more regions; which regions combine most.

**Ingredient roles**
- Mixing by `food_group`: observed vs expected links between groups (assortativity by group).
- Typology of ingredients: universal, regional, niche (number of cuisines vs concentration).

**Recipes as the unit**
- Recipe typicality: mean backbone strength of a recipe's ingredient pairs; which countries are most atypical?
- Recipe size by country and diet; minimal ingredient sets covering most of a cuisine.

**Practical angles**
- Allergen removal as an attack (reuse the robustness code): which allergen is most embedded?
- Diet transition cost: remove meat or all animal products; how many recipes lose a core ingredient, who becomes a hub?
- Missing ingredients: pairs with high neighbourhood overlap that never co-occur (untried combinations).

**Checks on the whole analysis**
- Bipartite null model (randomise the recipe-ingredient network, keep recipe sizes and ingredient counts): does the backbone clustering gap (0.53 vs 0.13) survive? `library.randomise_ingredient_graphs` already does this shuffle; build the backbone on it.
- Subsample recipes (e.g. half): are the hubs and clustering stable?
- Nestedness of the bipartite network (do rare ingredients only appear with common ones?).
- Domain bias: does a single source website drive structure or communities?

## Open questions
- Minimum recipe count per country before its backbone is trusted.
- Does any single `domain` (source website) drive the community structure?
