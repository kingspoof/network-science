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
- Roger decides the minimum recipe count per country before a regional backbone is trusted. Done: 500 recipes for
  signature profiles, 2,000 for backbones (see Signature ingredients).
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

## Communities (owner: Roger, `analysis/communities.ipynb`)

Network: unweighted backbone (6,516 nodes, 84,089 links). It gave the highest modularity and the most recognisable
communities. The full network is near-clique and only gives popularity groups. Null model: configuration model.

| | Q | NMI across seeds | NMI with origin region | NMI with diet |
|---|---|---|---|---|
| Louvain (50 seeds) | 0.520 ± 0.003 | 0.81 | 0.32-0.39 | 0.08-0.12 |
| Leiden (50 seeds) | 0.523 ± 0.001 | 0.89 | 0.32-0.39 | 0.08-0.12 |
| Label Propagation (50 seeds) | 0.35 ± 0.16 | 0.56 (min 0.08: some runs collapse into one community) | 0.32-0.39 | 0.08-0.12 |
| Consensus of the 50 Louvain runs | 0.523 | NMI 0.90 with Louvain / Leiden | | |
| Configuration model (degree-preserving) | 0.139 ± 0.001 | | | |
| Chance level (shuffled labels) | | | < 0.09 | < 0.09 |

- **About 7 large communities.** Two are functional and used everywhere: savoury Western basics (salt, garlic, onion,
  olive oil) and baking (sugar, egg, butter, flour). Five are regional: East Asia (soy sauce, sesame oil, sake),
  Southeast Asia (ginger, shallot, coconut milk), South Asia (cumin, coriander, turmeric), the Americas (avocado,
  jalapeño, tortilla) and West Africa (palm oil, crayfish, scotch bonnet).
- **Ingredients group by where they are cooked, not by diet.** NMI is highest with origin region (0.32-0.39), then
  macro-region (0.27-0.32), food group (0.15-0.22) and diet (0.08-0.12), for every algorithm.
- **Not explained by the degrees.** Under the configuration model Q drops from 0.52 to 0.14.
- **Algorithms agree.** Louvain and Leiden: NMI 0.93. Girvan-Newman on a strict backbone (level 1e-175, ~770 nodes):
  Q = 0.583 against 0.607 for Louvain, NMI 0.70-0.83 with the others. The exact Girvan-Newman on the full backbone
  (`girvan_newman_full.py`, 10 h, results in `analysis/results/`) peaks at Q = 0.421: the same 7 large communities,
  but ~3,300 ingredients end up alone, because edge betweenness cuts off the periphery first.
- **Robust to how the backbone is built.** Backbones from 7.7k to 220k links keep 5-8 large communities, with NMI
  0.66-0.82 with the reference and 0.33-0.37 with origin region. Removing links at random lowers NMI with the reference
  slowly (0.85 at 10% removed, 0.73 at 50%, 0.61 at 80%), while NMI with origin region barely moves (0.35 to 0.31).
- **Firmness.** 79% of ingredients have a consensus membership score >= 0.9. The least firm popular ingredients are
  the ones shared between cuisines: white vinegar, tomato purée, ketchup, garlic, shrimp, carrot, oyster sauce, cumin,
  lime juice, ginger. These are candidate bridges, and could explain the early breakdown under degree attack (for Jonas).

Caveats:
- "Origin region" is derived from the same recipes (where an ingredient is over-represented), so it is not fully
  independent of the network.
- Diet is compared per ingredient. A per-recipe comparison can now use `library.recipe_diets`.
- There is no dish category in `recipes.pkl`, so the planned comparison with dish category cannot be done.
- Rare ingredients (~25%) are not in the backbone, so they have no community.
- Domain bias (one website shaping a community) is not yet tested.
- The consensus partition is not yet saved to `analysis/results/` for others to reuse.

## Anti-network / taboos (owner: Lucien)
_Not started._ Use `significant_links(..., tail="under")`; restrict to ingredients above a recipe-count threshold.

## Substitutes (owner: Lucien)
_Not started._ Idea: high neighbourhood overlap in the full network but low direct co-occurrence; check against `food_group`.

## Signature ingredients (owner: Roger, `analysis/signatures.ipynb`)
Signatures themselves: _not started._ Idea: per-country over-representation, plus per-region backbones to look for
onion/carrot/celery-type triangles. Done so far: the groundwork, i.e. which groups have enough recipes and whether
websites or language distort them.

**Minimum recipe count (decided).** Method: draw two separate random samples of `R` recipes from the same country, and
one sample from each of two different countries. Then find the `R` at which same-country samples agree clearly more
than different-country samples. This was measured on the 12 countries with at least 16,000 recipes, with 3 seeds.
Signature profile = log over-representation of the 1,173 ingredients used in >= 500 recipes; agreement = Pearson r.
Backbone = the usual test on the sample alone; agreement = overlap of the link sets (Jaccard).

| | minimum | evidence | groups that pass |
|---|---|---|---|
| signature profile | **500 recipes** | same country: r 0.81 (90% of comparisons >= 0.75), above every pair of neighbouring countries (median 0.46) | 68 countries, 34 languages |
| backbone | **2,000 recipes** | same and different countries separate only from 1,000 recipes; the same-country overlap levels off from 2,000 (0.54, max 0.59 at 8,000) | 50 countries, 30 languages |

**Website bias: neglected at country level.** Many countries come from a single website, so we compared 87 websites
(>= 2,000 recipes, 1,000 per sample). Two halves of one website agree at r 0.87, two websites of the same country at
0.70, and websites of different countries at 0.21. A website does add its own style, but the country effect is about
three times larger (0.70 - 0.21 against 0.87 - 0.70). So a single website stands for its country well enough, and we
treat websites as samples of their country. Exceptions and limits: Spain's two websites agree at only 0.27. For
backbones the website effect is relatively larger (overlap 0.47 within a website, 0.22 between websites of one country,
0.07 between countries), so backbone comparisons of single-website countries are weaker evidence.

**Language as a marker of cuisine (tested).** Hypothesis: language marks a cuisine better than country does
(Chile/Colombia vs US/UK/Australia). Pairs of the 59 countries with >= 1,000 recipes, profile r:

| | same region | other region |
|---|---|---|
| same language | 0.46 | 0.26 |
| other language | 0.34 | 0.13 |

Partly supported. Sharing a language raises similarity in both columns, but geography is the stronger factor:
neighbours with different languages are more alike than distant countries with the same language. The most similar
distant same-language pairs follow colonial history (GB-ZA, AU-ZA, BO-ES, DZ-FR, BR-PT). The least similar are
English-language websites from Asia (GB-PH, IE-PH, CN-ZA). So language is used only as a second lens on the cuisine map
(colour by language), not as the grouping.
Caveats: 47% of recipes have no detected language; a country's language is the most common language of its recipes,
which for IN, PH, CN means the website's language, not the cuisine's.

Results for reuse: `analysis/results/country_agreement_1000.csv` (country x country agreement, 1,000 recipes, mean of
3 seeds), `analysis/results/country_info.csv` (language, region, websites, recipes per country).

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
- Does any single `domain` (source website) drive the community structure? (At country level the website effect is
  small, see Signature ingredients. Not yet tested for the communities.)
