"""Diet of a recipe, derived from the diets of its ingredients (ingredient_info.pkl only labels ingredients).

Ingredient diets are ordered from strictest to most permissive: vegan < vegetarian < pescatarian < meat.
A recipe gets the most permissive diet among its ingredients: one egg makes it vegetarian, one shrimp pescatarian,
one piece of bacon omnivore.

Ingredients with diet "unknown" (broth, bouillon, sauce, seasoning mixes, ...) can be animal-based or not.
They can only make a recipe more permissive, never stricter. So a recipe that already has a meat ingredient is
omnivore regardless of them; any other recipe that contains one is "unknown" (with unknown="exclude", the default),
so the vegan and vegetarian subsets contain no recipe that might secretly use chicken broth.
"""
import numpy as np
import pandas as pd

DIETS = ["vegan", "vegetarian", "pescatarian", "omnivore"]
_RANK = {"vegan": 0, "vegetarian": 1, "pescatarian": 2, "meat": 3}


def recipe_diets(ingredient_info: pd.DataFrame, unknown: str = "exclude") -> pd.Series:
    """Diet of every recipe: one of DIETS, or "unknown". Index: recipe id.

    unknown: "exclude" (default) labels a recipe "unknown" if an ingredient of unknown diet could change its label;
             "ignore" drops ingredients of unknown diet and labels the recipe by the rest.
    """
    if unknown not in ("exclude", "ignore"):
        raise ValueError('unknown must be "exclude" or "ignore"')
    pairs = ingredient_info[["diet", "recipe_ids"]].explode("recipe_ids").dropna(subset=["recipe_ids"])
    rank = pairs["diet"].map(_RANK)  # NaN for "unknown"
    by_recipe = pd.DataFrame({"recipe": pairs["recipe_ids"].astype(np.int64), "rank": rank, "unknown": rank.isna()})
    by_recipe = by_recipe.groupby("recipe").agg(rank=("rank", "max"), unknown=("unknown", "any"))

    labels = pd.Series(np.array(DIETS + ["unknown"], dtype=object)[by_recipe["rank"].fillna(4).astype(int)],
                       index=by_recipe.index, name="diet")
    if unknown == "exclude":
        labels[by_recipe["unknown"] & (by_recipe["rank"] < 3)] = "unknown"
    return labels


def diet_subset(ingredient_info: pd.DataFrame, diet: str, inclusive: bool = True, unknown: str = "exclude") -> np.ndarray:
    """Recipe ids of one diet, ready for Cooccurrence(info, recipe_subset=...).

    inclusive=True (default): every recipe that someone on this diet can eat, so "vegetarian" includes the vegan
    recipes and "pescatarian" includes both. inclusive=False: only recipes whose label is exactly this diet.
    "omnivore" means recipes with at least one meat ingredient either way.
    """
    if diet not in DIETS:
        raise ValueError(f"diet must be one of {DIETS}")
    labels = recipe_diets(ingredient_info, unknown)
    allowed = DIETS[: DIETS.index(diet) + 1] if inclusive and diet != "omnivore" else [diet]
    return labels.index[labels.isin(allowed)].to_numpy()
