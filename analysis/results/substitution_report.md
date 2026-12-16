## Ingredient substitution

### Method

Direct neighbours in the co-occurrence graph are not useful for finding substitutes: the largest hub is connected to 8,458 of the 8,612 ingredients, and substitutes need not appear in the same recipe. We therefore compare each pair's number of shared recipes with a null model that shuffles ingredients across recipes while keeping recipe sizes and ingredient frequencies (mean of 10 shuffles, with a minimum expected count of 1/10). From this we compute the positive pointwise mutual information (PPMI) of each pair, ignoring pairs with fewer than five shared recipes.

For a removed ingredient, every candidate receives three scores:

- **Role:** cosine similarity between the PPMI vectors of the candidate and the removed ingredient, i.e. whether they have similar partners.
- **Name:** cosine similarity between the embeddings of the two names (EmbeddingGemma 300M).
- **Fit:** mean PPMI between the candidate and the other ingredients of the recipe.

Candidates must occur in at least 50 recipes and not already be in the recipe. We shortlist the 50 with the best combined rank on role and name, and order them by fit.

The examples and figures below use this ordering by fit. The benchmark further down shows that it can be improved.

### Results

For lime zest in a soup-like recipe with lemongrass, galangal and fish sauce (recipe 191202), the top suggestions include lime, lime wedge and lime rind. For fish sauce in the same recipe, fermented fish sauce and shrimp paste are plausible, whereas milkfish is not.

The embeddings change the results considerably. For lime zest, fish sauce, galangal and chicken stock, the top ten with and without name similarity share only one to three ingredients. By our reading, name similarity favours ingredients of the same kind, while the graph alone often returns ingredients that are used *together with* the removed one.

### Predicting a removed ingredient

Substitutes have no known right answer, but a related task does. We removed one random ingredient from each recipe and ranked all others using only the remaining ones. Removed and suggested ingredients occur in at least 50 recipes. We sampled 2,000 validation and 2,000 test recipes (with at least five ingredients) and took all of them out of the co-occurrence counts (the shuffle expectation was rescaled, not recomputed). We compared six rankings:

- **Popularity** (baseline): the most frequent ingredient first.
- **PPMI:** our fit score.
- **Conditional:** the mean share of each remaining ingredient's recipes that contain the candidate.
- **Embedding:** similarity to the remaining ingredients' name embeddings.
- **Tempered:** conditional divided by popularity to the power α.
- **Random walk:** a random walk with restart from the remaining ingredients, also divided by popularity to the power α.

The parameters were chosen by hit@10 on the validation recipes: α = 0.4 for tempered, and a continuation probability of 0.1 with α = 0.5 for the walk. All results below are from the test recipes (Figure: `prediction_hit_at_k.pdf`).

| Ranking | Hit@1 | Hit@10 | Median rank |
|---|---|---|---|
| Tempered | 16.6% | 48.9% | 11 |
| Random walk | 16.5% | 48.4% | 11 |
| Conditional | 14.0% | 44.1% | 16 |
| Popularity | 7.4% | 32.8% | 36 |
| PPMI (fit) | 1.2% | 8.1% | 317 |
| Embedding | 0.4% | 2.6% | 426 |

The results depend strongly on how frequent the removed ingredient is (hit@10, three groups of similar size):

| Removed ingredient | Tempered | Random walk | Conditional | Popularity | PPMI |
|---|---|---|---|---|---|
| Common | 94.6% | 91.0% | 98.3% | 96.1% | 0.2% |
| Medium | 42.7% | 41.7% | 32.5% | 2.6% | 5.7% |
| Rare | 9.6% | 12.9% | 1.6% | 0.0% | 18.4% |

Correcting for popularity helps most for ingredients of medium frequency and costs a little for common ones. PPMI remains the best for rare ingredients. The random walk does no better than the tempered score, and its chosen continuation probability is the smallest we tried, which suggests that indirect links add little here. We therefore prefer the simpler tempered score. In the lime zest example, no ranking places it in the top 100; the best is the random walk at rank 106.

This test measures what belongs in a recipe, not what can replace an ingredient, so it does not validate the substitutes. It does show that fit, which we still use to order the substitutes, is a weak measure of belonging for all but rare ingredients.

### Benchmark against published substitutions

To test substitution itself, we used Recipe1MSubs (Fatemi et al., 2023, *Learning to Substitute Ingredients in Recipes*), which collects substitutions that users mentioned in recipe comments, together with the ingredients of each recipe. We matched its ingredient names to ours by exact name or simple plural, and kept examples whose substitute occurs in at least 50 of our recipes and is not already in the recipe: 7,761 of 10,729 validation and 7,671 of 10,747 test examples. For every example we ranked all candidates and looked up the ingredient the user had used. The weight of fit in the last ordering was chosen by MRR (mean reciprocal rank) on the validation examples; it was 0.1, the smallest value tried. All results are from the test examples.

| Ordering | Hit@1 | Hit@3 | Hit@10 | MRR |
|---|---|---|---|---|
| Popularity (baseline) | 0.3% | 1.6% | 9.1% | 0.028 |
| Role only | 1.8% | 3.9% | 9.8% | 0.046 |
| Name only | 0.7% | 3.9% | 13.5% | 0.051 |
| Role + name | 3.4% | 12.0% | 24.7% | 0.107 |
| Role + name shortlist, sorted by fit | 3.8% | 9.2% | 21.0% | 0.092 |
| Role + name shortlist, sorted by tempered score | 5.1% | 12.7% | 27.8% | 0.120 |
| Role + name + 0.1 × fit (combined ranks) | 6.9% | 14.7% | 26.9% | 0.136 |

- **Role and name complement each other:** combined, they are far better than either alone.
- **Sorting by fit hurts:** compared with role + name, hit@10 falls by 3.8 points (95% bootstrap interval over recipes: 2.7 to 4.8).
- **A little fit helps:** as a weakly weighted third rank it raises hit@10 by 2.2 points (1.6 to 2.8) and MRR by 0.029 (0.026 to 0.033).
- **The tempered score also helps** when used to sort the shortlist: hit@10 rises by 3.0 points (2.0 to 4.1). It gives the best hit@10, while the weighted fit gives the best hit@1 and MRR.

Recipe context is therefore useful for substitution, but as a minor signal or with a correction for popularity, not as the plain PPMI ordering we started with. In an earlier reading of four examples we had judged the tempered ordering worse; the benchmark does not support that impression.

### Limitations

- **Incomplete ground truth.** A comment usually names one substitute, so other valid suggestions count as misses. About 29% of the benchmark examples could not be used, so the results cover only ingredients we could match and that are frequent enough.
- **Fit is a weak ordering.** As both tests show, sorting by it favours rare, distinctive pairings.
- **Fit rewards companions.** Because the shortlist is ordered by fit, ingredients that suit the dish can outrank closer substitutes. For fish sauce, tom yum paste ranks above shrimp paste despite a much lower role score (0.18 against 0.34).
- **Universal ingredients.** For salt, most suggestions are other seasonings that do not add saltiness. For water, broth is sensible but glass noodles and Nile tilapia are not. A likely explanation is that ingredients used in all kinds of dishes have few distinctive partners.
- **Names are not function.** Embeddings can follow shared words (milkfish for fish sauce) and return near-duplicates of ingredients, including ones close to something already in the recipe (lime leaf alongside kaffir lime leaf).
- **No culinary properties.** The method ignores quantities, preparation steps, taste and texture. It cannot know that a substitute must, for example, be liquid or salty.

A natural next step is to adopt one of the two better orderings in the substitution function and figures, and to try further weights below 0.1.
