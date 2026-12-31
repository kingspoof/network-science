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

Caveats: backbone loses ~25% of ingredients, mostly rare; only 3 null samples; no goodness-of-fit test for the power
law. Recipe cliques and popularity explain about half of the extra clustering and the early breakdown, but not the
disassortativity (see Backbone checks).

## Backbone checks (owner: Jonas, `analysis/backbone_checks.ipynb`)

Is the backbone's structure real, or an artifact? Bipartite null model: ingredients shuffled across recipes (recipe
sizes and ingredient counts kept, so recipe cliques stay; `library.shuffled_cooccurrences`, 5 seeds). On shuffled data
almost nothing is significant, so we compare the same number of strongest links (`Cooccurrence.top_links`). Fair
comparison: both sides only use pairs with an expected count >= 1 (62,083 of the 84,102 backbone pairs; below that
the test means nothing), and each network is compared with its own configuration model (3 seeds).

| expected count >= 1 | clustering (real / config.) | assortativity (real / config.) | breakdown, degree attack (real / config.) |
|---|---|---|---|
| backbone, real | 0.61 / 0.22 (2.8x) | -0.37 / -0.19 | 0.04 / 0.18 |
| shuffled recipes (5 seeds) | 0.41-0.43 / 0.24-0.25 (1.7x) | -0.25 / -0.25 | 0.02 / 0.10 |

- **Recipe cliques and popularity explain about half of the backbone's clustering beyond degrees** (shuffled 1.7x
  its configuration model, real 2.8x). The other half comes from which ingredients are combined.
- ~~The disassortativity comes from how ingredients are combined.~~ **Not robust (check 2026-12-16, backbone_checks
  section 2, length-corrected comparison).** With the recipe-length correction (factor 1.07) on both sides, shuffled
  recipes are far more disassortative than their degrees predict (-0.50 vs -0.09), more than the real backbone (-0.37
  vs -0.17). Shuffled top links are noise, so they depend on how the expected count is computed. Clustering holds and
  gets stronger: shuffled 0.11-0.12, 1.4-1.6x its configuration model, real 0.59, 3.1x.
- **Early breakdown is not evidence of structure.** Shuffled recipes break down even earlier (0.02 vs 0.04), also
  relative to their own configuration model. Popular hubs with rare ingredients hanging on them are fragile whatever
  the combinations. The breakdown point also depends on the periphery (0.15 for the full backbone, 0.04 with
  expected >= 1), so compare it only at equal restriction.
- **Correction:** an earlier version said "recipe cliques do not explain the backbone" (shuffled: clustering 0.02,
  assortativity +0.24, breakdown 0.54). That comparison was unfair: without the restriction, the strongest shuffled
  links are mostly chance meetings of rare ingredients (expected count far below 1).
- **The full network's clustering is entirely cliques and popularity**: shuffled recipes are even more clustered (0.81)
  than real ones (0.73).
- **The significance test has few, harmless false positives**: ~715 pairs per shuffle (0.85% of the backbone), all
  among very popular ingredients (salt with sugar, garlic, water, egg) with observed / expected ~1.1, caused by long
  recipes. With the recipe-length correction ~12 remain; that backbone (78,785 pairs) gives the same results
  (global_structure section 4).

- **Japan does not drive the results** (15% of recipes): without it clustering 0.53, assortativity -0.22, breakdown
  0.15, the same as removing 140k random recipes; 85% of links stay (87% random); only Japanese ingredients (yuzu,
  shiso, myoga, mentsuyu, natto) lose their links.

Caveats: shuffled networks span more ingredients (6,400-6,500 vs 4,431), hence the comparison with each network's own
configuration model.

**Mixed cuisines: the country-stratified backbone.** Recipes with a country (922k). Expected count within countries
(`Cooccurrence.stratified_expected`, moved from `links_fusion.ipynb` into `library/`). Each network against its own
configuration model (3 seeds: mean, breakdown range).

| backbone | links | clustering (real / config.) | assortativity (real / config.) | degree attack (real / config.) |
|---|---|---|---|---|
| pooled | 82,987 | 0.53 / 0.13 | -0.23 / -0.13 | 0.15 / 0.20 |
| stratified by country | 44,924 | 0.46 / 0.13 | -0.22 / -0.15 | 0.12 / 0.16 |
| stratified by region | 55,496 | 0.47 / 0.12 | -0.20 / -0.14 | 0.14 / 0.17-0.18 |
| control: random groups | 82,878 | 0.53 / 0.13 | -0.23 / -0.13 | 0.15 / 0.20 |
| control: pooled cut to 44,956 strongest | 44,917 | 0.51 / 0.12 | -0.23 / -0.13 | 0.13 / 0.18 |

- **The global structure survives without the mixed-cuisine links.** Clustering stays 3.5x the configuration model,
  the backbone stays more disassortative than its degrees predict, and it still breaks down earlier under attack
  (the gap shrinks from 0.05 to 0.03-0.04). Random groups change nothing, so the effect is real stratification.
- Stratifying lowers clustering a little beyond the size effect (0.46 vs 0.51 at equal size): part of the triangles
  are "same cuisine" triangles.
- **National ingredients get their links from their cuisine, universal ones from cooking.** The hubs that lose most
  links are cuisine markers or national names: sesame salt and perilla oil (Korea), seasoning powder, mushroom
  bouillon and MSG, rice wine, double cream (UK), crème fraîche (France), sea salt, cooking oil (keep 10-22%).
  Hubs that keep almost all their links are combined on purpose everywhere: bell pepper (101%), granulated sugar, egg,
  ground meat, ketchup, eggplant, banana, cheese, chicken breast, cocoa powder, onion, sugar (91-96%).
- Biggest hubs, pooled: garlic, onion, scallion, olive oil, ginger, soy sauce, pepper, black pepper, shallot, bay
  leaf. Stratified by country: onion, garlic, olive oil, black pepper, tomato, bay leaf, carrot, pepper, sugar,
  ginger. Soy sauce, scallion and shallot drop out: much of their degree is "used in East Asian cooking", not
  "combined with many things".

## What holds the backbone together? (owner: Jonas, `analysis/breakdown.ipynb`)

Backbone (6,516 ingredients) with Roger's consensus communities. Shuffled recipes break down even earlier (Backbone
checks), so the fragility itself comes from popularity; the question here is how it breaks.

- **It crumbles, it does not split into cuisines.** Under the degree attack every community leaves the largest
  component at the same pace. At 15% removed the largest component (2,665) still mixes all cuisines; the rest is
  2,372 single ingredients plus tiny clusters of variants (ube, mandarin, speculoos, shiso/shochu, sago).
- **Satellites explain the fragility.** 43% of non-hub ingredients (2,372, median degree 2) are linked only to the 15%
  best-connected ones (garlic, onion, scallion, ginger, olive oil, soy sauce ...). Rare ingredients attach to hubs, not
  to each other (the disassortativity). Americas and West Africa have the fewest satellites and hold longest.
- **Hubs matter more than bridges.** Removing the ingredients with most links into other communities breaks it later
  (0.19) than removing the best-connected (0.16 static, 0.15 recalculated). Main cross-cuisine bridges: garlic, ginger,
  bay leaf, coriander, water, carrot, cumin; most cross-cuisine among well-connected ingredients: white vinegar,
  water, coriander, cumin, avocado, yogurt, carrot, lime juice, shrimp (65-76% of their links).
- **Participation coefficient (Guimerà-Amaral roles).** The backbone is far more modular than its degrees imply:
  median participation 0.14 (configuration model 0.67, 3 seeds; *review 2026-12-16: this null is circular, it applies the
  real communities to the rewired links; use Roger's modularity 0.52 vs 0.14 instead*). 127 connector hubs (garlic, onion, scallion, ginger,
  soy sauce, pepper) and 79 provincial hubs that stay in their cuisine (olive oil, sesame oil, powdered sugar,
  parsley, thyme); the configuration model has almost only kinless hubs. At equal degree, bridges matter less:
  removing the more bridging ingredient of each equally connected pair leaves more of the backbone in one piece
  (88.6% vs 84.8% at 5% removed, 75.2% vs 70.8% at 15%).
- **No allergen or food group holds cooking together.** Removing all ingredients of one allergen leaves 98-100%
  connected, the same as degree-matched random removal, even milk (883 ingredients, 52% of recipes, 18% of links) and
  gluten (966, 57% of recipes). Without all animal products (2,221 ingredients, 41% of links) 96.5% stays connected
  and every community survives: 54-88% of each community's ingredients are vegan.
  Spread of the 20 random draws (added 2026-12-16 for the report figure; in the report, section 4.5): no
  group breaks the backbone more than random removal. Six leave it slightly more connected than all 20 draws: meat,
  meat and seafood, all animal products (nested, so one result), gluten, tree nut and crustacean; margins below one
  percentage point (all animal products 96.5% vs at most 96.1%). Milk lies inside the random range (17 of 20 draws higher).

Caveats: static removal (no rewiring or substitution); degree-matched baseline by degree deciles.

## Communities (owner: Roger, `analysis/communities.ipynb`)

Network: unweighted backbone (6,516 nodes, 84,089 links). It gave the highest modularity and the most recognisable
communities. The full network is near-clique and only gives popularity groups. Null model: configuration model.

| | Q | NMI across seeds | NMI with origin region | NMI with diet |
|---|---|---|---|---|
| Louvain (50 seeds) | 0.520 ± 0.003 | 0.81 | 0.37 | 0.09 |
| Leiden (50 seeds) | 0.523 ± 0.001 | 0.89 | 0.36 | 0.09 |
| Label Propagation (50 seeds) | 0.35 ± 0.16 | 0.56 (min 0.08: some runs collapse into one community) | 0.23 | 0.09 |
| Consensus of the 50 Louvain runs | 0.523 | NMI 0.90 with Louvain / Leiden | 0.37 | 0.09 |
| Configuration model (degree-preserving) | 0.139 ± 0.001 | | | |
| Chance level (shuffled labels) | | | < 0.09 | < 0.09 |

- **About 7 large communities.** Two are functional and used everywhere: savoury Western basics (salt, garlic, onion,
  olive oil) and baking (sugar, egg, butter, flour). Five are regional: East Asia (soy sauce, sesame oil, sake),
  Southeast Asia (ginger, shallot, coconut milk), South Asia (cumin, coriander, turmeric), the Americas (avocado,
  jalapeño, tortilla) and West Africa (palm oil, crayfish, scotch bonnet).
- **Ingredients group by where they are cooked, not by diet.** For Louvain, Leiden and the consensus, NMI is
  highest with origin region (0.36-0.37), then macro-region (0.28-0.30), food group (0.15) and diet (0.09). Every
  algorithm gives this order on the strict backbone (0.33-0.39, 0.30-0.33, 0.19-0.22, 0.10-0.12). On the full backbone
  the three weaker algorithms match the macro-region slightly better than the origin region (0.26-0.30 vs 0.23-0.27).
- **Not explained by the degrees.** Under the configuration model Q drops from 0.52 to 0.14.
- **Algorithms agree.** Louvain and Leiden: NMI 0.93. Girvan-Newman on a strict backbone (level 1e-175, ~770 nodes):
  Q = 0.583 against 0.607 for Louvain, NMI 0.70-0.83 with the others. The exact Girvan-Newman on the full backbone
  (`girvan_newman_full.py`, 10 h, results in `analysis/results/`) peaks at Q = 0.421: the same 7 large communities,
  but ~3,300 ingredients end up alone, because edge betweenness cuts off the periphery first.
- **Robust to how the backbone is built.** Backbones from 7.7k to 220k links keep 5-8 large communities, with NMI
  0.66-0.82 with the reference and 0.35-0.39 with origin region. Removing links at random lowers NMI with the reference
  slowly (0.85 at 10% removed, 0.73 at 50%, 0.61 at 80%), while NMI with origin region barely moves (0.36 to 0.32).
- **Firmness.** 79% of ingredients have a consensus membership score >= 0.9. The least firm popular ingredients are
  the ones shared between cuisines: white vinegar, tomato purée, ketchup, garlic, shrimp, carrot, oyster sauce, cumin,
  lime juice, ginger. These are candidate bridges, and could explain the early breakdown under degree attack (for Jonas).
- **No single website drives the structure** (section 9). Each community draws on many websites (the equivalent of
  20-55 equally large ones; the largest gives at most 19% of a community's ingredient uses). Removing any one of the 13
  largest or most concentrated websites and rebuilding the backbone leaves NMI with the consensus at 0.84-0.88
  (0.87 with nothing removed, 5 Leiden runs each). The worst drops are only ~0.02 below removing the same number of
  random recipes. Two small regional communities are the exception. **West Africa** (42 ingredients) disappears
  without afrifoodnetwork.com (612 recipes; best match 0.04 vs 0.90 after random removal) or without cookpad.com
  (0.06 vs 0.94). **Americas** gets weaker without recetasnestle.com.mx (0.10 vs 0.38), but Leiden recovers it only
  weakly anyway (0.26 on the intact backbone). Southeast Asia gets weaker without cookpad.com (0.70 vs 0.88) but
  survives.

Results for reuse: `analysis/results/consensus_partition.csv`, one row per backbone ingredient: `community` (id,
0 = largest), `community_label` (its 3 most used ingredients), `community_size` and `membership_score` (share of the
50 Louvain runs in which the ingredient sits with its consensus community; low = shared between communities, a
candidate bridge).

Caveats:
- "Origin region" is derived from the same recipes (where an ingredient is over-represented), so it is not fully
  independent of the network.
- Diet is compared per ingredient. A per-recipe comparison can now use `library.recipe_diets`.
- There is no dish category in `recipes.pkl`, so the planned comparison with dish category cannot be done.
- Rare ingredients (~25%) are not in the backbone, so they have no community.
- The West Africa and Americas communities rest on one or two websites. Report them as tentative.
- About half of the backbone links only reflect that two ingredients belong to the same cuisines (see Universal vs
  local links). Without them South and Southeast Asia merge, so the
  regional communities mean "used in the same cuisines" more than "combined in the same recipes".

## Hubs and node level (owner: Lucien, `analysis/hubs.ipynb`, `analysis/node-level.ipynb`)

**Hubs of the backbone** (6,516 ingredients, 84,089 links; exact betweenness, `hubs.ipynb`; report 4.2):
- Garlic is rank 1 in all five centralities (degree, betweenness, eigenvector, closeness, PageRank), onion rank 2-4.
  Degree top ten: garlic, onion, scallion, ginger, olive oil, soy sauce, pepper, black pepper, shallot, bay leaf.
- The hubs of the full network are not the hubs of the backbone: by degree salt is 17th, water 22nd, sugar 24th,
  butter 15th, egg 39th, flour 65th. (Jonas's `structure.tex` says salt 18; the degree is 480, rank 17, ties checked.)
- Some ingredients are central by one measure only (`hubs.ipynb` §6, tested 2026-12-28):
  - salt, 17th by degree but 3rd by eigenvector and 2nd by closeness, has fewer partners than the top hubs but the
    best-connected ones: it links to 63 of the 100 best-connected ingredients (40 peers closest in degree, 341-618:
    median 40.5, max 58), mean partner degree 129 (peers median 96, max 116).
  - sugar, 2nd by betweenness but 113th by eigenvector, sits in the sweet community (308 of 438 links) and links it to
    East Asia (58), Southeast Asia (55) and South Asia (14), hardly to savoury Western (3). 76% of its betweenness comes
    from paths between sweet and East Asian (46%) or Southeast Asian (30%) ingredients, 5% from sweet / savoury Western.
    The sweet community has the lowest mean eigenvector of the large communities (0.015, savoury Western 0.046), hence
    sugar's low eigenvector rank. So sugar bridges baking and Asian cooking (sugar in savoury Asian dishes), **not**
    sweet and savoury in general.
  - In the configuration model (5 seeds) both rank close to their degree rank (salt 13-20, sugar 16-27 in every
    measure), so both patterns come from the combinations.
- The measures agree (Spearman 0.76-0.98, mean 0.89 over the 10 pairs; top-20 overlap 14.6 of 20), degree with PageRank
  (0.98) and eigenvector with closeness (0.98) most, betweenness least (0.76 with eigenvector).
- **Against the configuration model the agreement is clearly lower:** 0.89 against 0.95 (5 seeds, top-20 overlap 14.6
  against 18.7). The backbone's hubs are not simply its most popular ingredients.
- **Shuffled recipes** (keep recipe sizes, ingredient counts and the cliques; random combinations) give a backbone with the
  same number of links (62,083) but more ingredients (about 6,400 against 4,431, mean degree 19 against 28), so raw
  agreement values are not comparable. Each network is therefore compared with its own configuration model (3 seeds each):

  | | agreement | own configuration model | gap | top-20 overlap gap |
  |---|---|---|---|---|
  | restricted backbone | 0.924 | 0.949 | -0.025 | -4.6 |
  | shuffled recipes (mean of 5) | 0.933 | 0.915 | +0.018 | -0.6 |

  Recipe structure and popularity alone do not lower the agreement (shuffled recipes agree slightly more than their
  configuration model); the real network agrees less. The lower agreement comes from which ingredients are combined.
  Per pair of measures (`hubs_agreement.pdf` b): the full backbone is below its configuration model in all 10 pairs (largest
  gap betweenness / eigenvector -0.14), the restricted backbone in 9 of 10, shuffled recipes above theirs in 8 of 10.
  Seed noise (std of the mean agreement over seeds 0.001-0.002) is far below these gaps, so more seeds are not needed.
- Caveats: the gaps are small in absolute terms (the full backbone's gap to its configuration model is -0.06); only 3
  configuration seeds per network; Spearman is dominated by the many low-degree ingredients, the top-20 overlap looks at
  hubs only. Raw comparison of the restricted backbone with shuffled recipes (0.92 against 0.93; real higher in 3 of 10
  pairs, lower in 7) is not size-matched and should not be quoted.
- The old centrality figures in `report/figures/` (`centrality_*.pdf`, `clustering_betweenness.pdf`) are skeleton
  placeholders (a 51-node toy graph), not results; `hubs_agreement.pdf` replaces them.

**Full network** (`node-level.ipynb`, 8,612 nodes, 1,748,421 links; null models: degree-preserving edge swap, 5 graphs,
and shuffled recipes, 3 graphs):
- Degree assortativity -0.36 (log-log slope of the average neighbour degree -0.33). Both nulls reproduce it (-0.36 and
  -0.39), so the disassortativity of the full network follows from the heavy-tailed degrees: the largest hub is linked to
  8,458 of the 8,612 ingredients. Weighted, the slope is flat (0.02), as it is for shuffled recipes (0.00): the strongest
  ties go to the most frequent ingredients (salt, water, sugar).
- Real ingredients form about a third fewer distinct pairs than shuffled recipes (1.75M against about 2.65M links).
- Clustering (mean local C / weighted C^w / global C): real 0.73 / 0.88 / 0.22; edge swap 0.66 / 0.66 / 0.20; shuffled
  recipes 0.81 / 0.93 / 0.26. C falls with degree, from about 1 for rare ingredients to 0.05 for the largest hubs, which the
  nulls reproduce, so it is no evidence of hierarchy. The real network is *less* clustered than shuffled recipes: ingredients
  are spread over more groups (cuisines, dish types) that are not all linked.
- Caveat: the full-network results are not part of the report (the centralities of the full network, with 500 sampled
  betweenness pivots, were removed from the notebook on 2026-12-30; `hubs.ipynb` has them on the backbone).

## Anti-network / taboos (owner: Lucien, `analysis/anti_network.ipynb`)

Pairs of common ingredients (at least 500 recipes: 1,158 ingredients, 669,903 pairs; 922,136 recipes with a country) that
share far fewer recipes than their popularity predicts. Same Poisson test and Bonferroni threshold as the backbone, lower
tail, over **all** pairs: `significant_links(tail="under")` only tests pairs that share at least one recipe, so it misses
pairs that never meet (significant once the expected count is above about 22). Avoided = significant and at most 10% of
the expected shared recipes (with this many recipes small deviations are significant: butter and scallion 5,515 against
17,780 expected).
- 20,433 pairs (3.1%) are avoided, 7,294 of them never share a recipe. **Shuffled recipes (3 seeds): 0**, so it is no
  artefact of recipe sizes and popularity. Country labels permuted: 20,435 (the stratification then changes nothing).
- Within countries (expected counts computed inside each country, as `stratified_expected`): 10,680 avoided (1.6%), 3,284
  never together. 41% of the pooled pairs (8,460) stay avoided: dish clashes. The other 11,973 are cuisine splits (butter
  with sesame oil, baking powder with soy sauce).
- The anti-network is sweet baking against savoury cooking. Most avoided partners: powdered sugar 512, vanilla extract 474,
  cocoa powder 407, vanilla sugar, dark chocolate, vanilla, condensed milk, strawberry. They avoid garlic, onion, pepper,
  olive oil: garlic and vanilla extract share 15 recipes where 7,706 are expected. Chicken and vanilla extract 3 against
  767, chicken and cocoa powder 5 against 526; baking powder is not avoided with chicken (batters).
- Caveats: the 10% cut is a choice and has no sensitivity check; the country is that of the website, so "within a
  country" still mixes dish types and means "not explained by cuisine"; near-synonyms (vanilla, vanilla extract, vanilla
  sugar) inflate the hub counts; avoidance means different kinds of dishes, not a rule. 300 strongest pairs:
  `analysis/results/anti_network_pairs.csv`. Report: short paragraph in 4.7.

## Substitutes (owner: Lucien, `analysis/substitution.ipynb`, `analysis/substitution_checks.ipynb`)

Full write-up with method and limitations: `analysis/results/substitution_report.md`. Report 4.7.

**The network alone cannot name substitutes** (`substitution_checks.ipynb`; Jonas agrees from the meat side):
- Remove one ingredient from a random recipe (2,000 recipes): 98.5% of the candidates (ingredients in at least 50 recipes)
  are still linked to a remaining ingredient in the full network (median 100%), 30.8% in the backbone.
- 7,671 Recipe1MSubs test examples: the true substitute is linked to the rest of the recipe in 99.6% (full) and 82.3%
  (backbone), equally frequent candidates in 98.5% and 61.3%. The true substitute shares a recipe with the original in
  90.5% (full) / 29.9% (backbone) against 77.2% / 16.3% for equally frequent candidates. Substitutes are not ingredients
  that never meet; they are about twice as often significant partners of the original. Neighbours are companions and
  context at least as much as replacements.

**Scores:** role (cosine of PPMI vectors against the shuffle null model, min 5 shared recipes), name (EmbeddingGemma
300M cosine), fit (mean PPMI with the rest of the recipe). Candidates in at least 50 recipes.

**Benchmark** (Recipe1MSubs, Fatemi et al. 2023; 7,671 of 10,747 test examples usable, one random split, weights chosen
on 7,761 validation examples):

| Ordering | hit@1 | hit@3 | hit@10 | MRR |
|---|---|---|---|---|
| popularity (baseline) | 0.3% | 1.6% | 9.1% | 0.028 |
| role | 1.8% | 3.9% | 9.8% | 0.046 |
| name | 0.7% | 3.9% | 13.5% | 0.051 |
| role + name | 3.4% | 12.0% | 24.7% | 0.107 |
| shortlist (role + name) sorted by fit | 3.8% | 9.2% | 21.0% | 0.092 |
| shortlist sorted by tempered score | 5.1% | 12.7% | 27.8% | 0.120 |
| role + name + 0.1 fit | 6.9% | 14.7% | 26.9% | 0.136 |

- Role alone barely beats popularity; name helps; role and name complement each other. Sorting by fit *hurts* (hit@10 -3.8
  points, 95% bootstrap over recipes 2.7 to 4.8), a small weight on fit helps (+2.2, 1.6 to 2.8), tempered sorting +3.0
  (2.0 to 4.1). Fit rewards companions (tom yum paste ahead of shrimp paste for fish sauce).
- **Finishing a recipe** (remove one ingredient, rank all others with the rest; 2,000 test recipes, taken out of the
  counts): tempered (conditional / popularity^0.4) hit@10 48.9% (median rank 11), random walk 48.4%, conditional 44.1%,
  popularity 32.8%, PPMI fit 8.1%, name embeddings 2.6%. Depends on frequency: common ingredients popularity already 96.1%,
  medium tempered 42.7% against 2.6%, rare PPMI 18.4%. This measures what belongs in a recipe, not what replaces it.
- Caveats: one named substitute per comment (other valid ones count as misses); 29% of the examples cannot be matched;
  Recipe1M is mostly US recipes and many swaps are fats or seasonings; universal ingredients (salt, water) get weak
  suggestions; no quantities or taste. The numbers are not comparable with Jonas's meat test (percentile against equally
  frequent meat-free candidates, popularity 0.72), only the conclusion is.

Note from Jonas (meat replacements, `analysis/meat_replacements.ipynb`), in case it is useful:
- **Neighbourhood overlap finds dish context.** My first replacement method was close to your idea (overlap of
  neighbours, backbone or recipe level). It "replaced" chicken with lime, clove and curry powder: they are cooked with
  the same meats, so they share the meat's context. Subtracting the candidate's own context in the group where the
  original is present removed them (`library.replacement_scores`).
- **Test against a popularity baseline.** Against what users actually substituted (Recipe1MSubs, see the data source
  note under Open questions) the number of recipes of the candidate alone scored 0.72 (0.5 = chance); the context-vector
  gain scored 0.54. `library.replacements.matched_percentile` compares the true substitute only with equally popular
  candidates.
- **Candidates**: ingredients allowed in the target diet with at least 200 recipes in each of the two groups compared
  (below that the context is empty), thinned to equal recipe counts in both groups; PPMI with stratified expected
  counts, minimum expected 5.
- **Helpers** in `library.replacements`: `percentile_of_substitutes`, `matched_percentile`, `cluster_bootstrap_mean`
  (bootstrap over unique pairs, since many comments repeat one pair), `bootstrap_mean`.
- Many Recipe1MSubs comments are fat or seasoning swaps, not same-food-group replacements (only 354 of the 771
  meat -> meat-free comments could be scored), so a substitute list built on `food_group` will be judged on a mixture.

## Signature ingredients (owner: Roger, `analysis/signatures.ipynb`)
Part 1: which groups have enough recipes, and whether websites or language distort them. Part 2: signature
ingredients, signature triangles and the cuisine similarity map (below).

**Minimum recipe count (decided).** Method: draw two separate random samples of `R` recipes from the same country, and
one sample from each of two different countries. Then find the `R` at which same-country samples agree clearly more
than different-country samples. This was measured on the 12 countries with at least 16,000 recipes, with 3 seeds.
Signature profile = log over-representation of the 1,173 ingredients used in >= 500 recipes; agreement = Pearson r.
Backbone = the usual test on the sample alone; agreement = overlap of the link sets (Jaccard).

| | minimum | evidence | groups that pass |
|---|---|---|---|
| signature profile | **500 recipes** | same country: r 0.81 (89% of comparisons >= 0.75), above almost every pair of neighbouring countries (median 0.50) | 69 countries, 38 languages |
| backbone | **2,000 recipes** | same and different countries separate only from 1,000 recipes; the same-country overlap levels off from 2,000 (0.54, max 0.58 at 8,000) | 51 countries, 34 languages |

**Website bias: neglected at country level.** Many countries come from a single website, so we compared 94 websites
(>= 2,000 recipes, 1,000 per sample). Two halves of one website agree at r 0.88, two websites of the same country at
0.70, and websites of different countries and languages at 0.18. A website does add its own style, but the country effect is about
three times larger (0.70 - 0.18 against 0.88 - 0.70). So a single website stands for its country well enough, and we
treat websites as samples of their country. Exceptions and limits: Spain's two websites agree at only 0.27. For
backbones the website effect is relatively larger (overlap 0.48 within a website, 0.21 between websites of one country,
0.06 between countries), so backbone comparisons of single-website countries are weaker evidence.

**Language as a marker of cuisine (tested).** Hypothesis: language marks a cuisine better than country does
(Chile/Colombia vs US/UK/Australia). Pairs of the 60 countries with >= 1,000 recipes, profile r:

| | same region | other region |
|---|---|---|
| same language | 0.50 | 0.25 |
| other language | 0.34 | 0.12 |

Partly supported. Sharing a language raises similarity in both columns, but geography is the stronger factor:
neighbours with different languages are more alike than distant countries with the same language. The most similar
distant same-language pairs follow colonial history (GB-ZA, BO-ES, AU-ZA, DZ-FR, BR-PT). The least similar are
English-language websites from Asia (GB-PH, IE-PH, CN-ZA). So language is used only as a second lens on the cuisine map
(colour by language), not as the grouping.
Caveats: language is the website's configured language (column `language`), not `detected_language`, which labels whole
websites wrongly (most Taiwanese recipes as Korean); cookpad.com counts as one website per country; a country's language is the most common language of its recipes,
which for IN, PH, CN means the website's language, not the cuisine's.

**Signature ingredients.** 69 countries with >= 500 recipes. An ingredient qualifies if it is significantly
over-represented against all other recipes (Poisson, Bonferroni over countries x ingredients), has lift >= 2 and is used
in >= 2% of the country's recipes. Ranking is by `p_in * log(p_in / p_out)` (contribution to the KL divergence), which
favours ingredients that are both common and distinctive. 2,515 country-ingredient pairs qualify. In the 40 countries
with several websites, 82% of the top-5 signatures are over-represented on at least 2 of them. Examples: India
asafetida, curry leaf, urad dal; China Shaoxing wine, light and dark soy sauce; Nigeria crayfish, habanero, palm oil;
Peru aji amarillo, aji panca; Germany vegetable broth, Schmand; Italy extra virgin olive oil, Parmigiano Reggiano.

**Signature triangles.** 51 countries with >= 2,000 recipes; triangles of the country's backbone among ingredients in
>= 2% of its recipes (63,687). We rank by the cohesion ratio: how much more often the three are combined in the
country than their own popularity there and the combining habits elsewhere predict. The ratio is tested with Poisson,
Bonferroni. 1,245 triangles are significant. Examples: Philippine adobo (bay leaf, soy sauce, vinegar, x15.9), Korean
chili powder, mirin, onion (x13.8), Spanish olive oil, garlic, vinegar (x7.7), Algerian coriander, onion, pepper
(x7.6), Hungarian bell pepper, paprika, tomato (x4.4), Belgian milk, nutmeg, potato, South Indian coconut, mustard
seed, oil. **Mirepoix** (carrot, celery, onion): strongest in Italy (x5.5, 2.9% of recipes, the soffritto). France
also combines the three more than elsewhere (x2.4), but only 0.8% of its recipes use all three (celery in 1.4%).

**Cuisine similarity map.** Each country's signature profile from 500 recipes, correlation averaged over 10 seeds,
average-linkage tree.
- The best cut by silhouette is Asia vs the rest (silhouette 0.26, stability ARI 1.00).
- The best finer cut (>= 4 clusters) is 11 clusters (silhouette 0.18, stability 0.97; 10 and 12 are almost as good, 0.17):
  - Iberia with Latin America
  - Germanic and Nordic Europe, with Canada
  - Central and Eastern Europe
  - Mediterranean (IT, FR, GR, DZ, AL, IL)
  - Southeast Asia (ID, VN, MY, TH)
  - China with the Philippines
  - Japan, Taiwan, Korea
  - Middle East (TR, SA, EG, LB, IR)
  - India with Bangladesh
  - two English-language groups that cross regions: US, CM, NG, TT and ZA, GB, AU
- NMI of the 11 clusters with region is 0.71 (chance 0.25), with language 0.67 (chance 0.51).
- Silhouettes are low at every cut, so beyond Asia vs the rest the cuisines form a continuum.

Caveats of part 2:
- Ingredient names depend on the website's language ("kosher salt", "superfine sugar", "pepper" vs "black pepper").
  Part of the English-language clusters may be vocabulary rather than cooking.
- A few top signatures are one website's artifacts and are flagged in the notebook (e.g. "di" in Italy).
- Triangles only cover ingredients in >= 2% of a country's recipes. Generic ingredients (salt, water, oil) still
  appear in many of them.

Results for reuse: `analysis/results/signature_ingredients.csv`, `signature_triangles.csv`,
`cuisine_similarity_500.csv` (countries x countries, 500 recipes, 10 seeds), `analysis/results/country_agreement_1000.csv` (country x country agreement, 1,000 recipes, mean of
3 seeds), `analysis/results/country_info.csv` (language, region, websites, recipes per country).

## Universal vs local links, fusion recipes (owner: Roger, `analysis/links_fusion.ipynb`)

**Universal vs local links.** Each of the 84,102 global backbone pairs tested in each of the 51 countries with
>= 2,000 recipes (all its recipes, Poisson, Bonferroni over the backbone links). Null: country labels shuffled among
these recipes (sizes kept, 3 seeds), so every "country" is a sample of one mixed cuisine.

| significant in | countries | null |
|---|---|---|
| >= 40 of 51 countries (universal) | 72 | 365 |
| exactly 1 country | 28,701 | 11,265 |
| no country | 41,589 (49%) | 56,194 |

- Universal links are few and basic: baking (egg, flour, butter, milk, sugar, baking powder), aromatic bases
  (garlic-onion, carrot-celery, onion-tomato), olive oil with garlic/oregano/basil, ginger and sesame oil with soy
  sauce, cinnamon-clove, apple-cinnamon, coriander-cumin.
- Link counts are comparable between links, not between countries (the US confirms 9.7k links, Latvia 144). Per
  country, at an equal 2,000 recipes (5 samples, majority): 1,029 of 1,487 links belong to one country's backbone only,
  69% confirmed on two websites. They are mostly dish-level pairings (green chutney + sev in India, corn husk + lard in
  Mexico, okra + sinigang mix in the Philippines) and sometimes a website's taste for foreign food
  (Cameroon's own links look American; only 14 of 86 are confirmed on a second website).

**Half of the backbone comes from mixing cuisines.** Backbone of the recipes with a country, once with the usual
expected count `n_a n_b / R` (pooled) and once summed within groups, `sum_c n_a,c n_b,c / R_c` (stratified).
- Stratified by country, 50% of the pooled links are no longer significant; by region 38%; by random groups of the
  same sizes 0.3% (3 seeds).
- The lost links have lift ~1.0 inside the countries (garlic-water, pepper-soy sauce, sugar-yogurt): the two
  ingredients belong to the same cuisines but are not combined more than by chance in any of them (Simpson's paradox).
- Communities partly rest on these links. Leiden on the country-stratified backbone: Q 0.48 (pooled 0.52), NMI 0.53
  with the pooled partition. Baking, savoury and East Asia stay; South and Southeast Asia merge (in all 5
  seeds, never on the pooled backbone). The North American community (mayonnaise, ketchup, sour cream) is unstable on both
  backbones (separate in 1 of 5 seeds each); the earlier claim that it dissolves is withdrawn.

**Fusion recipes.** 259 region markers: lift >= 5 vs the other regions, >= 1% of the region's recipes, significant,
over-represented on >= 2 of the region's websites, marker of one region only. A recipe uses a region if it has >= 2 of
its markers; fusion = uses >= 2 regions.
- 1.6% of recipes are fusion; 21.6% use only their own region, 4.1% exactly one foreign region (borrowed dish), 72.7%
  no region. Fusion share by origin: Southeast Asia 8.2%, Oceania 4.0%, South Asia 3.0%; Europe 0.6%, Middle East
  0.6%, Latin America 0.3%.
- Region pairs, against independence and within the recipe's origin region (Bonferroni over 36 pairs): most pairs are
  combined less than expected; Europe, Latin America and the Middle East with East Asia almost never (<= 1/16x).
  Above chance within origin: South + Southeast Asia (4,700 recipes, 1.6x), Oceania with Southeast Asia (3.3x), East
  Asia (2.5x) and South Asia (2.2x), Sub-Saharan Africa + South Asia (1.7x); 11 of 36 pairs in total.
- Southeast + East Asia has the most recipes (5,488), but barely above chance (1.1x within origin), and its lead rests on
  one marker: oyster sauce, a Chinese sauce that passes as Southeast Asian. Without it: 3,826 (0.95x) against 4,652 (1.7x)
  for South + Southeast Asia. Do not report the ranking of these two pairs as a result.
- South + Southeast Asia is old fusion: turmeric, clove, cardamom with shallot, lemongrass, coconut milk, galangal (the
  spice pastes of Indonesian, Malay, Thai cooking). Highest fusion shares: China 13.4% (8.0% without oyster sauce),
  Malaysia 11.3%, Thailand 9.8%, Indonesia 8.0%, Vietnam 6.9%; the four Southeast Asian countries reach only 0.95-1.45x
  their own ingredients shuffled among their recipes.
- Deliberate fusion is Western and English-language: Australia (4.8x its shuffle, mostly Southeast Asian markers),
  Ireland 2.6x, the US 2.4x, South Africa 2.4x, Taiwan 2.2x, Sweden 2.0x. (Bangladesh and Nigeria reach 2.7x, but on 31
  and 18 fusion recipes.)

Caveats:
- Markers are names. North America + South Asia (black bean, jalapeno, kosher salt with cilantro, chili powder) is
  Tex-Mex seasoning, not Indian food. Oceania and Sub-Saharan Africa markers are partly regional English words
  ("thickened cream", "cake flour"); a name filter for this also removed real markers, so it was not used.
- Shared tropical ingredients are assigned to one region (coconut milk to Southeast Asia, turmeric to South Asia), so
  the South / Southeast Asia boundary is fuzzy (Kerala recipes count as fusion).
- At 2,000 recipes a country backbone has a median of 71 links, so "only in this country" often means "not detected
  elsewhere".

Results for reuse: `analysis/results/own_links.csv`, `region_markers.csv`, `fusion_region_pairs.csv`,
`fusion_by_country.csv`.

## Dietary profiles (owner: Jonas, `analysis/diets.ipynb`)

Recipe diets from `library.diet` (each recipe exactly one diet; 16k recipes with broth/sauce of unknown origin left
out). Backbones on 100,000 random recipes per diet (3 seeds), each against its configuration model.

**Same structure, different dishes.** Every diet's backbone looks alike: clustering 0.43-0.46 (configuration
0.09-0.13), path length 3.4-3.5, breakdown under degree attack 0.16 (configuration 0.18-0.19). Leaving out meat does
not change how cooking is organised; what changes is which dishes and cuisines the recipes are (dish type = Roger's
consensus community holding most of a recipe's ingredients, `library.dish_types`; tie = two communities
hold equally many):

| recipes | savoury Western | sweet (baking, drinks) | East Asia | South Asia | tie | largest sources |
|---|---|---|---|---|---|---|
| vegan | 41% | 24% | 13% | 8% | 10% | JP 12%, TR 10%, IN 10% |
| vegetarian (not vegan) | 27% | **65%** | 2% | 2% | 4% | TR 15%, BR 12%, US 8% |
| pescatarian | 46% | 1% | **36%** | 1% | 7% | **JP 33%**, KR 8% |
| omnivore | 61% | 6% | 18% | 1% | 6% | JP 19%, BR 7%, US 7% |

- **Vegetarian mostly means baking** here: two thirds of vegetarian-only recipes are baking-type.
- **Hubs of vegan cooking that are rare in omnivore cooking** (mean degree, omnivore -> vegan): nutritional yeast
  (0 -> 48), tamari (0 -> 42), plant and almond milk, oat, chia seed, date, red lentil, gram flour; also ice, vodka and
  gin (cocktails count as vegan). Vegetarian: paneer (0 -> 62), gram flour, cauliflower, green pea, chaat masala,
  asafetida. These are NOT meat replacements: they barely occur in omnivore recipes, and the list mixes drinks, vegan
  products and Indian cooking (cuisine mix). The meat replacements are in the next section.
- **Meat companions (unmatched)**: lemongrass, kaffir lime leaf, galangal, candlenut, shallot, cooking wines, kecap
  manis, miso, saffron and potato starch lose 60-80% of their links without meat. This is mostly country mix: within
  Southeast Asia galangal is only slightly more common with meat (OR 1.18, against a crude 6.0). The real companions are the braising kit
  and grill sauces (see Meat companions and replacements).
- **Vegan pairings never in omnivore cooking** (3-10x stronger): Turkish/Middle Eastern salads (bulgur, pomegranate
  molasses, scallion, parsley, dill) and Indian vegetables (garam masala + potato, curry leaf + peanut, cauliflower +
  turmeric).
- **Who cooks without meat** (vegan + vegetarian, countries >= 2,000 recipes): India 89% (43% vegan), Turkey, Algeria,
  Lebanon 74-75%, Finland, Israel 70-71%. Least: Thailand 19%, Vietnam 22%, Japan 27%, Indonesia 27%, Philippines and Malaysia 32%. Korea 33% and
  Japan 28% pescatarian.

Caveats: diets differ in cuisine mix, so the unmatched meat companions mostly reflect which cuisines cook with meat
(the country-matched comparison is in the next section); dish type is a proxy; Japan supplies 15% of all recipes
and a third of the pescatarian ones; country shares depend on their websites.

## Meat companions and replacements (owner: Jonas, `analysis/meat_companions.ipynb`, `analysis/meat_replacements.ipynb`)

Savoury recipes only (`library.dish_types`: sweet community, ties and drinks removed), meat-free (vegan + vegetarian)
against omnivore. Country drives both meat use and how ingredients are combined, so every comparison is within
countries: Mantel-Haenszel odds ratio (OR) over country x recipe length strata (95% CI, BH over all tests), per-country
ORs, and label shuffles within countries as null.

**Report plan for this section (Jonas, decided 2026-12-16).** Most of the methods below are statistics, not network
science. In the final report both analyses are told as **a test of network methods on a practical question**. Pure
statistical methods are reported only where a network claim needs them as evidence; everything else stays in this file
and the notebooks.
- **Report (network science):**
  - Companions: degree in a backbone mixes how often an ingredient is used with whom it is combined. The first
    version's degree ratio was 56% usage and only 12% changed pairings (`meat_companions` §1.5). An ingredient keeps its
    pairings without meat (§1.4, one backbone per group). Dish types come from the communities.
  - Replacements: "same neighbours in the network" (structural equivalence: context vectors and reciprocal rank,
    `meat_replacements` §1, §4.3) finds dish partners, not replacements; candidate popularity beats it against what
    cooks reported. Exceptions: tofu, and the reciprocal rank's modest signal beyond popularity.
- **Only as supporting evidence** (one sentence each, details here): Mantel-Haenszel odds ratios within countries (the
  evidence that the corrected companions hold, red wine 27 of 29 countries), the Recipe1MSubs test and its bootstrap
  intervals (the external check of the network method).
- **Not in the report unless needed** (at most one sentence under limitations): paired control (E, §2), minimal pairs
  (A, §3), nutrition similarity (§6), the independent dish classifier and its kappa (§3.1 of `meat_companions`), the
  drink-like and threshold checks. Tofu is recovered by the context vectors too (0.90), so dropping E loses no claim.
- **Code cleanup at the end, not now:** once the report text is final, notebook sections and library code that no
  report claim uses can be removed (candidates: `meat_replacements` §2, §3, §6; `library/nutrition.py` together with
  the USDA download in `download_data.py` and `inflect` in `requirements.txt`; unused parts of
  `library/replacements.py`). Before removing anything: check that no other notebook imports it, and update the
  numbers here. Until then everything stays, because the numbers in this file come from it.
- **Text cleanup at the end, in the same pass** (only Jonas's notebooks; others decide for theirs): the notebooks
  hold about 9,700 words of explanation, much of it repeated in the notebook's findings table, in this file and later
  in the report. The interpretation belongs in the report; the notebooks are its evidence. (The tutors' solution
  notebooks explain a lot because they *are* the report there; we have a separate report, so their style shows how
  to write the interpretation, not where to put it.) Planned:
  - per section only the question, the method in one or two sentences and the null model. No interpretation,
    verdicts or hand-written findings tables (Jonas, 2026-12-31): those belong in the report and in this file;
  - text of removed sections goes with their code;
  - finally one check that every number in the report appears in a notebook output.
  Order: report text final, then code cleanup, then text cleanup. Markdown changes need no re-run; removed code does.

**Companions**
- **The braising kit goes with meat**: red wine OR 5.0 (4.6-5.4), cognac 4.9, port 4.9, brandy 4.7, dark beer 4.7,
  bouquet garni 5.2, juniper berry 3.9, prune 3.3. **Red wine is confirmed in 27 of the 29 countries where it can be
  tested**, juniper in 6/6, brandy 7/8, port 5/5.
- **Grill and fast food**: barbecue sauce 4.5 (12/12 countries), taco seasoning 3.6, ketchup 2.4 (33/40), hot
  dog and hamburger buns; Japanese yakiniku and tonkatsu sauce.
- Cooked instead of meat (OR < 1): nutritional yeast 0.02, jackfruit 0.11, asafetida 0.11, dals, tofu 0.44,
  chickpea 0.36.
- **The Southeast Asian "companions" are mostly confounding by country.** Crude OR 6.0-7.2, within countries 1.3-2.1,
  within Southeast Asia galangal 1.18 (1.07-1.31), candlenut 1.38, kaffir lime leaf 1.74, lemongrass 1.95. Galangal is
  no longer used as often with as without meat (the interval excludes 1), but its association is far weaker than the
  crude one.
- **Ingredients keep their pairings without meat**: median change of association strength (log lift) 0.09; the
  companions' pairings even get slightly stronger (red wine +0.10, juniper +0.20). Looser without meat: coconut, mint
  leaf, fenugreek seed.
- **Correction of the first version** (degree ratio in the backbone): the ratio is explained 56% by how often an
  ingredient is used in each group and only 12% by changed pairings. "Red wine loses its partners without meat" should
  read "red wine is rarely used without meat"; and red wine is confirmed in 27/29 countries, not 5.

**Replacements (second version: `analysis/meat_replacements.ipynb`, code in `library/replacements.py`; replaces the first
version, which was removed from `meat_companions.ipynb`)**

Savoury recipes with a country, meat-free (vegan + vegetarian) against omnivore, matched in size inside country x recipe
length. Tested against Recipe1MSubs: ingredient substitutions that users reported in recipe comments (354 of its 771
meat -> meat-free comments can be scored). Percentile: 0.5 is chance, 1 means the true substitute is ranked first;
intervals are bootstrapped over unique (original, substitute) pairs.
- **The first lists were dish context, not replacements.** Lime, clove and curry powder are cooked *with* the same
  meats; once the candidate's own omnivore context is subtracted they rank 409, 458 and 254 of 469 for chicken. The
  first backbone method found the meat in the candidate's reciprocal top 10 for only 9 of 90 pairs. Neither first method
  had been tested against external data.
- **Overall, popularity of the candidate beats the context methods.** Popularity alone 0.72 [0.68, 0.76]; context-vector
  gain 0.54 [0.46, 0.62]; paired control 0.52 [0.42, 0.61]; shuffled labels 0.51. People replace meat with common
  things.
- **Post-hoc split by the food group of the substitute: tofu is recovered.** Legume substitutes (tofu, beans, meat
  analogues; 86 comments, 30 unique pairs, 52 of the comments are tofu): paired control 0.87 [0.73, 0.94], context
  vectors 0.77 [0.54, 0.90]; tofu alone 0.97 and 0.90; without tofu (34 comments, 16 pairs) context vectors 0.57
  [0.32, 0.79] include 0.5, the paired control 0.71 [0.53, 0.84] does not (suggestive only). Fat, seasoning,
  dairy and grain swaps are below chance (0.36 and 0.43). Stocks -> vegetable stock / broth work (positive control).
  Popularity alone on the 52 tofu comments: percentile 0.82, so the raw values do not clearly beat it; among equally
  popular candidates context vectors 0.91 [0.69, 0.99], paired control 0.94 [0.76, 0.99], popularity 0.20
  (notebook section 4.2, added 2026-12-31).
- **Reciprocal rank carries a modest signal beyond popularity, but its lists are not usable.** The meat is the omnivore
  ingredient whose contexts the candidate occupies; against equally popular candidates 0.63 [0.57, 0.68] (popularity
  alone 0.51), for every kind of substitute. But its top five per meat are dish partners (chicken breast: cucumber, red
  onion, lemon juice; beef: carrot, vinegar; lamb: mint, parsley), and over 9 named meats only 8 of 45 top-five slots
  are substitutes reported in Recipe1MSubs, against 12 for the five most popular candidates (notebook section 4.3).
  Tofu and stocks are the only clear recoveries.
  The advantage holds on the 282 comments of section 6 (candidates with a nutrition score): +0.13 [0.03, 0.24] over
  popularity with the deciles of all 469 candidates (rules-only matching: +0.11 [0.00, 0.21]). Deciles recomputed on
  the scored candidates only (about 29 per decile) give +0.18 [0.08, 0.29] with the manual matching but +0.06
  [-0.01, 0.15] with the rules-only matching. There the reciprocal rank scores 0.64 in both, and it is the baseline
  that moves: popularity alone scores 0.47 with the manual matching and 0.58 rules only.
- **Few confident replacements.** Context vectors pass the null-calibrated filter for 28 (meat, candidate) cells in 17 of
  87 meats (chicken breast -> tofu; beef steak -> silken tofu). The paired control returns what
  meat-free cooking uses in general (olive oil, zucchini, eggplant, egg) for every meat. The two methods barely agree
  (Spearman 0.08 per meat).
- **Minimal pairs are not usable**: only 0.2% of omnivore recipes have a meat-free twin in the same country that
  differs only by the meat.
- Choices made before the evaluation, not tuned on Recipe1MSubs: candidates are thinned to equal recipe counts in both
  groups, minimum expected count 5. The clustered intervals and the food-group split were added after the first look.
- Caveats: Recipe1MSubs is mostly US home cooking, our recipes are not (Japan supplies the most). 417 comments cannot
  be scored because the substitute is too rare in our data ("vegetarian ground meat", 46 comments, and tempeh). Many
  comments are fat or seasoning swaps, not protein replacements.

**Nutrition as an outside comparison (`meat_replacements.ipynb` section 6).** Candidates ranked by how close they are to
the meat in protein share, fat share and protein per 100 g (USDA), with no recipes and no protein cut-off. All methods
are compared on the 282 comments (178 unique pairs) that every one of them can score. The main comparison was fixed
before the run; four matching corrections and the second popularity-matched measure came from a code review after it.
- **Nutrition similarity does not beat popularity:** 0.58 [0.50, 0.67] against 0.74 [0.70, 0.77], difference
  -0.16 [-0.24, -0.08]. Without the four post-review corrections the same (-0.16); without any manual matching
  correction -0.13 [-0.21, -0.06] (268 comments).
- **No method beats popularity here:** reciprocal rank ties it (+0.01 [-0.04, 0.05]), context-vector gain -0.19, paired
  control -0.20. Against equally popular candidates (deciles of all 469) the reciprocal rank keeps its advantage
  (+0.13, see above).
- **Its lists are mostly cheese and egg**, which resemble meat in protein and fat. For nine named meats, 3 of 45
  top-five foods are a reported substitute (tofu each time; popularity: 11). Names that map to the same USDA food
  (mozzarella / mozzarella cheese / pizza cheese) are counted as one food; counted by name it is 1 of 45.
- **Legume substitutes (tofu, beans; 80 comments, 27 pairs):** nutrition 0.89 [0.79, 0.95], paired control 0.87
  [0.72, 0.95], reciprocal rank 0.80 [0.63, 0.88], C gain 0.78, popularity 0.74; against equally popular candidates (deciles of all 469)
  nutrition 0.90, paired control 0.87, popularity 0.41. A nutrient table finds them about as well as the network.
  This split was added after the fact, with no paired test, and the intervals overlap.
- Caveats: 69 of 87 meats and 290 of 469 candidates have a score. 60 and 132 of them were matched by hand
  (AI-assisted), and no person has checked the matching yet. The USDA categories "Spices and Herbs" and "Fats and
  Oils" get no score (oils, lard, margarine); butter, cream, sugars and sauces are scored, because USDA files them
  elsewhere. Known limits of the rules, not corrected (second review): cooked entries can enter a "raw" median (apple;
  pork sausage, a reference meat), and a median can pool related foods (onion with spring onion, butter with ghee,
  salami with turkey salami). The conclusion is the same with the rules alone and with the manual matching.

Robustness: independent dish classifier (food groups only, kappa 0.75 / 0.46): 17/20 companions; without drink-like
recipes 20/20; length bins 17-20 of 20; the pairing change is stable across thresholds.

Limitations: structural replacements, checked against what cooks reported (Recipe1MSubs, mostly US); country is not
cuisine (an Indian curry on a British site is GB); dish type is inferred; some diet labels are wrong (Korean "sundae",
a blood sausage, is vegetarian); ORs describe co-use, not causes.

## Idea backlog (not started; claim one by putting your name next to it)

**Surprising pairs and ingredients**
- Most over-represented and most avoided pairs (observed / expected shared recipes).
- Popular but isolated (many recipes, low backbone degree) vs niche but well connected (few recipes, high degree).
- Residual of backbone degree vs recipe count: which ingredients are more versatile than their popularity suggests.

**Structure of the backbone**
- Community detection (Louvain/Leiden): do communities match cuisines, food groups, or something unexpected? (Done, Roger; the early breakdown is explained in "What holds the backbone together?", Jonas.)
- Bridge ingredients: betweenness and participation across communities. (Partly done, Jonas: links into other communities.)
- Which nodes go first under degree attack, and what detaches. (Done, Jonas.)
- Why the backbone is disassortative: who do low-degree nodes attach to (k_nn(k) plot)?
- Core (degree >= 50) vs full backbone, each against the configuration model.

**Across cuisines**
- Cuisine similarity map: one backbone or over-representation profile per country, cluster them. Geography, history, or surprises?
- Universal vs local links: in how many countries is each backbone link significant? (Done, Roger.)
- Cuisine diversity: entropy of ingredient use, share of recipes covered by the top 20 ingredients.
- Fusion recipes: recipes mixing signature ingredients of two or more regions; which regions combine most. (Done, Roger.)

**Ingredient roles**
- Mixing by `food_group`: observed vs expected links between groups (assortativity by group).
- Typology of ingredients: universal, regional, niche (number of cuisines vs concentration).

**Recipes as the unit**
- Recipe typicality: mean backbone strength of a recipe's ingredient pairs; which countries are most atypical?
- Recipe size by country and diet; minimal ingredient sets covering most of a cuisine.

**Practical angles**
- Allergen removal as an attack (reuse the robustness code): which allergen is most embedded? (Done, Jonas: none.)
- Diet transition cost: remove meat or all animal products; how many recipes lose a core ingredient, who becomes a hub? (Done, Jonas: diets.ipynb and breakdown.ipynb.)
- Missing ingredients: pairs with high neighbourhood overlap that never co-occur (untried combinations).

**Checks on the whole analysis**
- Bipartite null model (randomise the recipe-ingredient network, keep recipe sizes and ingredient counts): does the backbone clustering gap (0.53 vs 0.13) survive? (Done, Jonas: yes, see Backbone checks.)
- Subsample recipes (e.g. half): are the hubs and clustering stable?
- Nestedness of the bipartite network (do rare ingredients only appear with common ones?).
- Domain bias: does a single source website drive structure or communities?

## Open questions
- **Data switch (Roger, 2026-12-23): `recipes.pkl` of 2026-12-20.** Only the recipe metadata changed (country, region,
  language); ingredients, networks and communities are identical. SHA-256 of the new file:
  `3431234fe76f7e3c6701d4a6cd2c1d1ad483a2462dcf311a0f5758d0ac933312`.
  Re-run on the new data: `communities`, `signatures`, `links_fusion` and their CSVs. Jonas's `backbone_checks`,
  `diets`, `meat_companions` and `meat_replacements` were re-run on the same file (2026-12-23); the conclusion
  changes are in `findingUpdatedDataSet.md`. **Not re-run yet:** any country-based part of Lucien's notebooks.
  Roger's numbers quoted in Jonas's sections (`universal_roles.tex`, `diets.tex`) and in `REPRODUCE.md` are updated.
  For languages use the new column `language`, not `detected_language` (31,203 Taiwanese recipes are detected as Korean).
- (Answered: no single website drives the community structure, except the small West Africa and Americas
  communities; see Communities.)
- Half of the backbone links (50%) disappear when the expected count is computed within countries (see Universal vs
  local links). Do the global-structure results (clustering, assortativity, robustness) hold on the
  country-stratified backbone? (Answered, Jonas: yes, see Backbone checks. The stratified expected count is now
  `Cooccurrence.stratified_expected` in `library/`.)
- **New data source (Jonas): Recipe1MSubs**, ingredient substitutions that users reported in recipe comments (Fatemi et
  al. 2023, CC BY-NC 4.0, mostly US recipes). `python download_data.py` now also fetches it into
  `data.nosynch/recipe1msubs/` (SHA-256 checked); do not commit the raw pairs, only aggregated counts.
  `library.recipe1msubs_pairs(info)` maps its names onto ours and records how each name was matched (exact, synonym,
  dropped words, manual correction in `library.substitutes.MANUAL_MATCHES`); 771 of its swaps replace a meat by a
  vegan or vegetarian ingredient. It is external ground truth for anything about substitutes, not only meat.
- **New data source (Jonas): USDA FoodData Central, SR Legacy** (public domain), protein, fat and energy per 100 g.
  `python download_data.py` fetches it into `data.nosynch/usda/` (SHA-256 checked), and `library.match_usda` maps our
  ingredient names onto it. **Run `pip install -r requirements.txt` again:** the matching needs `inflect`.
- Jonas's parts, to discuss:
  - Done (Jonas): meat companions (`meat_companions.ipynb`), now with Mantel-Haenszel odds ratios within country x recipe length
    instead of backbone degrees, and meat replacements (`meat_replacements.ipynb`), tested against Recipe1MSubs (see
    Meat companions and replacements; the first version's red wine and oyster sauce claims are corrected there).
  - Done (Jonas): the bipartite null with a fair restriction (expected count >= 1) changes one claim: recipe cliques
    and popularity explain about half of the backbone's extra clustering and its early breakdown, not its
    disassortativity (see Backbone checks). The full-network clustering check (0.81 shuffled) is unaffected.
  - Decided (2026-12-16): cite Tumminello et al. 2011 for the backbone (`\citep{tumminello2011validated}`, entry in
    `report/thesis.bib`). Our backbone is their "statistically validated network" with a Poisson approximation instead
    of the hypergeometric test (slightly stricter for very popular ingredients). Sentence for the methods: "We keep a
    link only if two ingredients share significantly more recipes than expected from their popularity, i.e. a
    statistically validated network \citep{tumminello2011validated}, using a Poisson approximation to the
    hypergeometric test with Bonferroni correction at level 0.01."
  - Decided (team meeting, 2026-12-16): name it as a caveat in the report (data section and limitations): Japan
    supplies 15% of all recipes and a third of the pescatarian ones; the check below shows it does not drive the
    global results.
  - Done (Jonas): sensitivity check without Japanese recipes (`backbone_checks.ipynb` section 4). The global results
    do not depend on Japan: clustering 0.53, assortativity -0.22, breakdown 0.15 without it, the same as after
    removing 140k random recipes; 85% of the links stay (87% random), top hubs unchanged. Only Japanese ingredients
    (yuzu, shiso, myoga, mentsuyu, natto, ponzu) lose their links.
  - Done (Roger, 2026-12-29): `links_fusion.ipynb` uses `Cooccurrence.stratified_expected`; the results are identical.
  - (owner: Lucien and Jonas, decision: both) Clustering check: done. Both use the unweighted average local clustering; full network 0.732,
    edge swap 0.655, recipe shuffle 0.81 in both notebooks. Lucien also reports transitivity (0.220) and weighted
    clustering (0.878): name the measure in the report. Decided (2026-12-16): the report always says "average local
    clustering coefficient"; transitivity and weighted clustering only where needed, named as such.
- **Data documentation: how were `diet`, `food_group` and `allergens` made?** (Stating the LLM labelling in `dataset.tex` and
  `declarationofai.tex`: owner Lucien, decision: team. Human check of `label_sample.csv`: owner open, decision: team.) The labels come unchanged from the
  `ingredient_info` table in `recipes.db`; no code in the repo creates them. According to the report draft
  (`dataset.tex`), the ingredient names were translated and cleaned with Gemini, and the labels were apparently
  generated by an LLM too. The report should state this openly (model, prompt, kind of quality control; also in
  `declarationofai.tex`), not leave it out. Suggestion: check a random sample of labels by hand and report the error
  rate. Known error: Korean "sundae" (a blood sausage) is labelled vegetarian. All diet analyses (`diets.ipynb`,
  `meat_companions.ipynb`, `breakdown.ipynb`) depend on these labels.
  Label check (Jonas, `analysis/labels.ipynb`): `diet` and `food_group` are consistent. 200 random labels (100
  uniform, 100 weighted by recipes) had no clear error, only conventions (cheese with animal rennet counts as
  vegetarian, wine as vegan). Claude did this check; a human check of the sample is still open
  (`analysis/results/label_sample.csv`). A targeted search found 9 wrong labels (about 1,450 recipe mentions): gelatin
  variants ("gelatin" is labelled meat, but "gelatin sheet" vegetarian, "unflavored gelatin" vegan, gelatin desserts
  vegetarian), sundae, fish tofu. Whether to correct them is a separate decision (next item).
  Still open: who checks `label_sample.csv` by hand, and Lucien states the LLM labelling in `dataset.tex` and
  `declarationofai.tex`.
  *Update (Lucien, 2026-12-28): hand check done* (`analysis/results/label_check_human.xlsx`, `dataset_stats.ipynb` §4):
  the 200 sampled ingredients have 0 wrong diet, food-group or allergen labels (95% upper bound 1.8% each; food groups are
  broad on purpose, a mixed product goes by its main ingredient). Of the 26 ingredients flagged by the consistency checks,
  14 have a wrong allergen label (dark chocolate with milk; five celery products without celery), 11 a wrong diet
  (ponzu, caesar dressing and kimchi should be pescatarian; egg noodles, tarhonya, ranch seasoning, ... vegetarian) and
  frog is debatable; 18,694 mentions (0.21%), not corrected. The 9 targeted-search errors are confirmed. Claude's earlier
  `label_check_claude.csv` was never committed and is lost. `dataset.tex` states the LLM labelling and the hand check.
- **Decided (2026-12-16): (b) leave the labels and state the error rate in the report.** *Update (Jonas, 2026-12-16): the error rate goes in the data section and comes from a hand check of the random samples (`results/label_sample.csv`); who checks is open (not Jonas). The 9 errors of the targeted search are not stated, and the targeted search goes in the code cleanup.* Correct the nine known wrong diet labels? The targeted search in `labels.ipynb` found 9 wrong
  labels (gelatin variants, Korean sundae, fish tofu; about 1,450 mentions, under 1% of the recipes). Options:
  (a) correct them where `ingredient_info` is loaded (`library/data.py`), so all notebooks agree, then re-run `diets`,
  `meat_companions`, `meat_replacements` and `breakdown` and check `communities` (about an hour of compute; the numbers in
  the report change slightly); (b) leave the labels and report the error rate in the report. Not an option: correcting
  only in `recipe_diets()`, because notebooks that read `diet` directly would then disagree. To be decided before the
  report numbers are final. The team decides first; if it chooses (a), Jonas implements.
- **Decided (2026-12-16): leave them; the report states that no duplicate detection was done.** Remove duplicate
  recipes? Preprocessing removes repeated ingredients within a
  recipe, but not repeated recipes. Of the recipes with at least 8 ingredients, 12,287 (2.0%) have exactly the same
  ingredient set as an earlier one; with at least 12 ingredients, 2,842 (1.1%). 87% and 96% of these repeats are within
  one website, so they are probably reposts. Caveats: only ingredient sets were compared, not titles or text, in a
  one-off check that is not in a notebook. The effect on our results is untested. Options: (a) remove them in
  preprocessing and re-run everything; (b) first test whether one or two key results change; (c) name it as a
  limitation. Suggestion: (b).
- **(Owner: open, decision: team, NOT decided on 2026-12-16) Record which data version the report uses.** `download_data.py` checks the external
  files against fixed SHA-256 sums, but not our own files from the Hugging Face bucket. It downloads whatever is there
  and notes the version only on your own machine (`data.nosynch/.manifest.json`, not in git). So the repo does not say
  which data our numbers come from. Suggestion: commit the SHA-256 sums of the final data files.
- **Decided (2026-12-16): agreed, before anyone writes; each person fills in their own notebooks.** Report: link
  claims to code:
  1. Every report figure is saved by its notebook directly into `report/figures/` (named after the notebook, no
     manual exports).
  2. A `REPRODUCE.md` in the repo root, with a table: figure / table / claim in the report -> notebook and section ->
     output file (figure or CSV in `analysis/results/`), plus how to get the data (`python download_data.py`).
  3. Figure captions name the notebook ("from `meat_companions.ipynb`, §1.1").
  4. Submission as a ZIP: built with `git archive` from the final commit (only committed files, no data, venv or build
     files), with a git tag (e.g. `v1.0`) on that commit and the commit named in the report. Check whether the course
     wants the data in the ZIP or whether `download_data.py` is enough.

  (Owner: team, decision: team, still open) Optional: notebooks write key numbers into `report/numbers.tex` as LaTeX commands, so the text never holds a copied
  number. Agree before anyone writes, so all three parts follow the same scheme.
- **Report: NMI overlap (decided by Roger, 2026-12-29).** The NMI of the consensus communities with diet and origin region is
  given in 4.3 only; 4.6 (Diets) points to it. Jonas: please check the shortened paragraph in `diets.tex`.
- **TODO for the final review: section titles (decision: team).** Jonas renamed 4.5 to "Shared hubs and robustness" and
  4.6 to "Diets" (also in `report/OUTLINE.md`). Check all titles together at the end: no colons ("Regional:
  communities" reads oddly as a printed title) and one capitalisation rule (sentence case; `dataset.tex` mixes cases).
