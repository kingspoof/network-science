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
law. Recipe cliques are ruled out as the cause (see Backbone checks).

## Backbone checks (owner: Jonas, `analysis/backbone_checks.ipynb`)

Is the backbone's structure real, or an artifact? Bipartite null model: ingredients shuffled across recipes (recipe
sizes and ingredient counts kept, so recipe cliques stay; `library.shuffled_cooccurrences`, 5 seeds). On shuffled data
almost nothing is significant, so we compare the same number of strongest links (`Cooccurrence.top_links(k)`,
k = 84,102 = the real backbone).

| | clustering | path length | assortativity | breakdown, degree attack |
|---|---|---|---|---|
| backbone, real | 0.53 | 3.15 | -0.23 | 0.15 |
| backbone, configuration model | 0.13 | 2.96 | -0.13 | 0.20 |
| backbone size, shuffled recipes | 0.02 | 3.33 | +0.24 | 0.54-0.55 |
| full, real | 0.73 | 1.95 | -0.36 | |
| full, shuffled recipes | 0.81 | 1.93 | -0.46 | |

- **Recipe cliques do not explain the backbone.** Shuffled recipes give almost no triangles (0.02 vs 0.53), an
  assortative network and no early breakdown (0.54 vs 0.15). The structure comes from which ingredients are combined.
- **The full network's clustering is entirely cliques and popularity**: shuffled recipes are even more clustered (0.81)
  than real ones (0.73).
- **The significance test has few, harmless false positives**: ~715 pairs per shuffle (0.85% of the backbone), all
  among very popular ingredients (salt with sugar, garlic, water, egg) with observed / expected ~1.1, caused by long
  recipes. With the recipe-length correction ~12 remain; that backbone (78,785 pairs) gives the same results
  (global_structure section 4).

- **Japan does not drive the results** (15% of recipes): without it clustering 0.53, assortativity -0.22, breakdown
  0.15, the same as removing 140k random recipes; 85% of links stay (87% random); only Japanese ingredients (yuzu,
  shiso, myoga, mentsuyu, natto) lose their links.

Caveats: the shuffled backbone spans all 8,612 ingredients (real: 6,516), so degrees differ; the configuration model
is the comparison at equal degrees.

**Mixed cuisines: the country-stratified backbone.** Recipes with a country (871k). Expected count within countries
(`Cooccurrence.stratified_expected`, moved from `links_fusion.ipynb` into `library/`). Each network against its own
configuration model (1 seed).

| backbone | links | clustering (real / config.) | assortativity (real / config.) | degree attack (real / config.) |
|---|---|---|---|---|
| pooled | 78,733 | 0.52 / 0.13 | -0.23 / -0.13 | 0.15 / 0.20 |
| stratified by country | 42,940 | 0.46 / 0.13 | -0.22 / -0.14 | 0.13 / 0.16 |
| stratified by region | 52,994 | 0.47 / 0.12 | -0.20 / -0.13 | 0.14 / 0.17 |
| control: random groups | 78,623 | 0.53 / 0.12 | -0.23 / -0.13 | 0.15 / 0.20 |
| control: pooled cut to 42,970 strongest | 42,932 | 0.52 / 0.12 | -0.22 / -0.12 | 0.13 / 0.18 |

- **The global structure survives without the mixed-cuisine links.** Clustering stays 3.5x the configuration model,
  the backbone stays more disassortative than its degrees predict, and it still breaks down earlier under attack
  (the gap shrinks from 0.05 to 0.03). Random groups change nothing, so the effect is real stratification.
- Stratifying lowers clustering a little beyond the size effect (0.46 vs 0.52 at equal size): part of the triangles
  are "same cuisine" triangles.
- **National ingredients get their links from their cuisine, universal ones from cooking.** The hubs that lose most
  links are cuisine markers or national names: sesame salt and perilla oil (Korea), MSG, sweet soy sauce and kecap
  manis (Indonesia), rice wine, double cream (UK), crème fraîche (France), sea salt, cooking oil (keep 10-23%).
  Hubs that keep almost all their links are combined on purpose everywhere: bell pepper (100%), ketchup, egg,
  eggplant, chicken breast, ground meat, sugar, banana, breadcrumb (92-98%).
- Biggest hubs, pooled: garlic, onion, scallion, olive oil, ginger, soy sauce, pepper, black pepper, bay leaf,
  shallot, sesame oil, tomato. Stratified by country: garlic, onion, olive oil, black pepper, tomato, carrot, bay
  leaf, pepper, sugar, salt, scallion, ginger. Soy sauce and sesame oil drop out: much of their degree is "used in East
  Asian cooking", not "combined with many things".

## What holds the backbone together? (owner: Jonas, `analysis/breakdown.ipynb`)

Backbone (6,516 ingredients) with Roger's consensus communities.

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
- **No allergen or food group holds cooking together.** Removing all ingredients of one allergen leaves 98-100%
  connected, the same as degree-matched random removal, even milk (883 ingredients, 52% of recipes, 18% of links) and
  gluten (966, 57% of recipes). Without all animal products (2,221 ingredients, 41% of links) 96.5% stays connected
  and every community survives: 54-88% of each community's ingredients are vegan.

Caveats: static removal (no rewiring or substitution); degree-matched baseline by degree deciles.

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
  local links). Without them South and Southeast Asia merge and the North American community dissolves, so the
  regional communities mean "used in the same cuisines" more than "combined in the same recipes".

## Anti-network / taboos (owner: Lucien)
_Not started._ Use `significant_links(..., tail="under")`; restrict to ingredients above a recipe-count threshold.

## Substitutes (owner: Lucien)
_Not started._ Idea: high neighbourhood overlap in the full network but low direct co-occurrence; check against `food_group`.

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

**Signature ingredients.** 68 countries with >= 500 recipes. An ingredient qualifies if it is significantly
over-represented against all other recipes (Poisson, Bonferroni over countries x ingredients), has lift >= 2 and is used
in >= 2% of the country's recipes. Ranking is by `p_in * log(p_in / p_out)` (contribution to the KL divergence), which
favours ingredients that are both common and distinctive. 2,492 country-ingredient pairs qualify. In the 39 countries
with several websites, 82% of the top-5 signatures are over-represented on at least 2 of them. Examples: India
asafetida, curry leaf, urad dal; China Shaoxing wine, light and dark soy sauce; Nigeria crayfish, habanero, palm oil;
Peru aji amarillo, aji panca; Germany vegetable broth, Schmand; Italy extra virgin olive oil, Parmigiano Reggiano.

**Signature triangles.** 50 countries with >= 2,000 recipes; triangles of the country's backbone among ingredients in
>= 2% of its recipes (58,098). We rank by the cohesion ratio: how much more often the three are combined in the
country than their own popularity there and the combining habits elsewhere predict. The ratio is tested with Poisson,
Bonferroni. 1,129 triangles are significant. Examples: Philippine adobo (bay leaf, soy sauce, vinegar, x15.9), Korean
chili powder, mirin, onion (x13.8), Spanish olive oil, garlic, vinegar (x7.7), Algerian coriander, onion, pepper
(x7.6), Hungarian bell pepper, paprika, tomato (x4.4), Belgian milk, nutmeg, potato, South Indian coconut, mustard
seed, oil. **Mirepoix** (carrot, celery, onion): strongest in Italy (x5.5, 2.9% of recipes, the soffritto). France
also combines the three more than elsewhere (x2.4), but only 0.8% of its recipes use all three (celery in 1.4%).

**Cuisine similarity map.** Each country's signature profile from 500 recipes, correlation averaged over 10 seeds,
average-linkage tree.
- The best cut by silhouette is Asia vs the rest (silhouette 0.26, stability ARI 0.96).
- The best finer cut (>= 4 clusters) is 10 clusters (silhouette 0.17, stability 0.96):
  - Iberia with Latin America
  - Germanic and Nordic Europe
  - Central and Eastern Europe
  - Mediterranean (IT, FR, GR, DZ, AL, IL)
  - Southeast Asia with China
  - Japan, Taiwan, Korea
  - Turkey with Saudi Arabia
  - India alone
  - two English-language groups that cross regions: US, CA, LB, CM, EG, NG, IR and ZA, GB, AU
- NMI of the 10 clusters with region is 0.70 (chance 0.23), with language 0.65 (chance 0.47).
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

**Universal vs local links.** Each of the 84,102 global backbone pairs tested in each of the 50 countries with
>= 2,000 recipes (all its recipes, Poisson, Bonferroni over the backbone links). Null: country labels shuffled among
these recipes (sizes kept, 3 seeds), so every "country" is a sample of one mixed cuisine.

| significant in | countries | null |
|---|---|---|
| >= 40 of 50 countries (universal) | 54 | 255 |
| exactly 1 country | 27,699 | 11,056 |
| no country | 43,480 (52%) | 56,739 |

- Universal links are few and basic: baking (egg, flour, butter, milk, sugar, baking powder), aromatic bases
  (garlic-onion, carrot-celery, onion-tomato), olive oil with garlic/oregano/basil, ginger and sesame oil with soy
  sauce, cinnamon-clove, apple-cinnamon, coriander-cumin.
- Link counts are comparable between links, not between countries (the US confirms 9.7k links, Latvia 144). Per
  country, at an equal 2,000 recipes (5 samples, majority): 984 of 1,447 links belong to one country's backbone only,
  67% confirmed on two websites. They are mostly dish-level pairings (green chutney + sev in India, corn husk + lard in
  Mexico, okra + sinigang mix in the Philippines) and sometimes a website's taste for foreign food.

**Half of the backbone comes from mixing cuisines.** Backbone of the recipes with a country, once with the usual
expected count `n_a n_b / R` (pooled) and once summed within groups, `sum_c n_a,c n_b,c / R_c` (stratified).
- Stratified by country, 49% of the pooled links are no longer significant; by region 37%; by random groups of the
  same sizes 0.3% (3 seeds).
- The lost links have lift ~1.0 inside the countries (garlic-water, pepper-soy sauce, sugar-yogurt): the two
  ingredients belong to the same cuisines but are not combined more than by chance in any of them (Simpson's paradox).
- Communities partly rest on these links. Leiden on the country-stratified backbone: Q 0.48 (pooled 0.52), NMI 0.53
  with the pooled partition. Baking, savoury and East Asia stay; South and Southeast Asia merge; the North American
  community (mayonnaise, ketchup, sour cream) dissolves.

**Fusion recipes.** 268 region markers: lift >= 5 vs the other regions, >= 1% of the region's recipes, significant,
over-represented on >= 2 of the region's websites, marker of one region only. A recipe uses a region if it has >= 2 of
its markers; fusion = uses >= 2 regions.
- 1.1% of recipes are fusion; 20.7% use only their own region, 4.3% exactly one foreign region (borrowed dish), 73.9%
  no region. Fusion share by origin: Southeast Asia 6.6%, Oceania 3.6%, South Asia 2.8%; Europe 0.6%, Middle East
  0.5%, Latin America 0.3%.
- Region pairs, against independence and within the recipe's origin region (Bonferroni over 36 pairs): most pairs are
  combined less than expected; Europe, Latin America and the Middle East with East Asia almost never (<= 1/16x).
  Above chance within origin: South + Southeast Asia (2,684 recipes, 1.7x), Oceania with Southeast Asia (3.8x), East
  Asia (2.3x) and South Asia (2.2x), Sub-Saharan Africa + South Asia (1.6x).
- The largest pair is old fusion: turmeric, clove, coconut with shallot, coconut milk, lemongrass, galangal (the spice
  pastes of Indonesian, Malay, Thai cooking). Thailand, Vietnam, Indonesia and Malaysia have the most fusion (6-14% of
  recipes) but only 1.1-1.3x their own ingredients shuffled among their recipes.
- Deliberate fusion is Western and English-language: Australia (4.6x its shuffle, mostly Southeast Asian markers),
  Ireland 2.9x, South Africa 2.3x, Taiwan 2.3x, the US 2.2x, Sweden 2.2x.

Caveats:
- Markers are names. North America + South Asia (garlic powder, onion powder, black bean with cilantro, chili powder) is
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
consensus community holding most of a recipe's ingredients):

| recipes | savoury Western | baking | East Asia | South Asia | largest sources |
|---|---|---|---|---|---|
| vegan | 49% | 26% | 13% | 8% | JP 12%, TR 10%, IN 10% |
| vegetarian (not vegan) | 30% | **65%** | 2% | 2% | TR 15%, BR 12%, US 8% |
| pescatarian | 51% | 2% | **37%** | 1% | **JP 33%**, KR 8% |
| omnivore | 66% | 6% | 18% | 1% | JP 19%, BR 7%, US 7% |

- **Vegetarian mostly means baking** here: two thirds of vegetarian-only recipes are baking-type.
- **Hubs of vegan cooking that are rare in omnivore cooking** (mean degree, omnivore -> vegan): nutritional yeast
  (0 -> 48), tamari (0 -> 42), plant and almond milk, oat, chia seed, date, red lentil, gram flour; also ice, vodka and
  gin (cocktails count as vegan). Vegetarian: paneer (0 -> 62), gram flour, cauliflower, green pea, chaat masala,
  asafetida. These are NOT meat replacements: they barely occur in omnivore recipes, and the list mixes drinks, vegan
  products and Indian cooking (cuisine mix). A real meat-replacement analysis is still open (see Open questions).
- **Meat companions**: plant ingredients that lose 60-80% of their links without meat: lemongrass, kaffir lime leaf,
  galangal, candlenut, shallot (Southeast Asian curry pastes), red and white wine, sake, rice wine, kecap manis, miso,
  saffron, potato starch.
- **Vegan pairings never in omnivore cooking** (3-10x stronger): Turkish/Middle Eastern salads (bulgur, pomegranate
  molasses, scallion, parsley, dill) and Indian vegetables (garam masala + potato, curry leaf + peanut, cauliflower +
  turmeric).
- **Who cooks without meat** (vegan + vegetarian, countries >= 2,000 recipes): India 89% (43% vegan), Turkey, Algeria,
  Lebanon 74-75%, Finland, Israel 70-71%. Least: Vietnam 25%, Japan 27%, Indonesia 28%, Philippines 32%. Korea 33% and
  Japan 28% pescatarian.

Caveats: diets differ in cuisine mix, so meat companions partly reflect which cuisines cook with meat (a
within-country comparison would separate this); dish type is a proxy; Japan supplies 15% of all recipes and a third of
the pescatarian ones; country shares depend on their websites.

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
- (Answered: no single website drives the community structure, except the small West Africa and Americas
  communities; see Communities.)
- Half of the backbone links (49%) disappear when the expected count is computed within countries (see Universal vs
  local links). Do the global-structure results (clustering, assortativity, robustness) hold on the
  country-stratified backbone? (Answered, Jonas: yes, see Backbone checks. The stratified expected count is now
  `Cooccurrence.stratified_expected` in `library/`.)
- Jonas's parts, to discuss:
  - To do (Jonas): meat companions and meat replacements, done properly. The current diet results compare whole
    diets, so they mix the effect of meat with differences in dishes (vegetarian is two thirds baking, cocktails count
    as vegan) and in cuisines (country decides both whether a recipe has meat and how its ingredients are combined:
    a confounder). The current analysis stays as the overview ("vegetarian means baking" is a finding); the meat
    questions get a new notebook:
    1. Savoury-only sample (no dish metadata in recipes.pkl, so classify by ingredients). Remove a recipe if Roger's
       consensus community holding most of its ingredients is "baking"; ties excluded. This community is really
       "sweet": it also removes 96% of cocktails (spirit + ice) and 88% (+9% ties) of recipes made only of drink-like
       ingredients, so no separate drinks rule (a hand-made list of drink ingredients would be arbitrary). The
       hand-made list is used only as a check: report how many drink-like recipes remain (~3%) and rerun without them
       (sensitivity). Report as "sweet dishes and drinks removed".
    2. Main comparison: meat-free (vegan + vegetarian) vs omnivore, matched by country (each country gives the same
       number of recipes to both groups), so differences cannot come from cuisine. ~158k recipes per group.
       Pescatarian left out (fish is neither side).
    3. Meat companions: redo the degree comparison on this sample. (The old result: lemongrass, galangal, kaffir lime
       leaf, candlenut, cooking wines, saffron lose 60-80% of their links without meat.)
    4. Meat replacements: for each meat, its neighbours in the omnivore backbone vs each plant ingredient's
       neighbours in the meat-free backbone (Jaccard). Do they find tofu, tempeh, seitan, lentils, chickpeas,
       jackfruit? (The old "risers" table is not about replacement.)
    5. Split: vegan vs vegetarian vs omnivore, country-matched (~63k each). Do vegans and vegetarians replace meat
       differently (tofu, legumes vs cheese, egg, paneer)?
    6. Per-country check: the same comparisons within each of the 22 countries with >= 2,000 savoury recipes per
       group. Report per country (or average only where the ingredient is used); Indonesia tests galangal,
       candlenut and kecap manis where they are cooked.
    Sampling: matching draws a random subset of the larger group per country, so use 5 matched samples (different
    seeds; the smaller group is used whole each time). A link counts if significant in >= 3 of 5 (majority, as in
    Roger's country backbones); degrees are averaged with their spread; a meat companion / replacement counts only
    if it is in the list in most samples (report "stable in x of 5"). Same for the per-country check.
    Small countries: in the pooled comparison every country contributes (min of its two groups, e.g. Thailand ~96
    each); no per-country minimum is needed there, but matching drops most of a small country's larger group, so its
    typical ingredients are rare in the sample. Apply a minimum recipe count per ingredient in each group before
    interpreting it, and report "not testable" otherwise. The per-country check only uses the 22 countries with
    >= 2,000 per group; add a per-region check that pools small countries of one region (e.g. TH, VN, MY, PH, ID),
    still matched by country, so Southeast Asia can be tested beyond Indonesia.
    Limits to state: matching only controls country (dish types within a country can still differ; country is a
    proxy for cuisine), and the result describes the matched mix of countries, not all recipes.
  - Japan supplies 15% of all recipes and a third of the pescatarian ones. A general caveat for the whole report?
  - Done (Jonas): sensitivity check without Japanese recipes (`backbone_checks.ipynb` section 4). The global results
    do not depend on Japan: clustering 0.53, assortativity -0.22, breakdown 0.15 without it, the same as after
    removing 140k random recipes; 85% of the links stay (87% random), top hubs unchanged. Only Japanese ingredients
    (yuzu, shiso, myoga, mentsuyu, natto, ponzu) lose their links.
  - Roger: `links_fusion.ipynb` still has its own `stratified_expected`; switch to `Cooccurrence.stratified_expected`?
  - Clustering check (Lucien and Jonas): done. Both use the unweighted average local clustering; full network 0.732,
    edge swap 0.655, recipe shuffle 0.81 in both notebooks. Lucien also reports transitivity (0.220) and weighted
    clustering (0.878): name the measure in the report.
