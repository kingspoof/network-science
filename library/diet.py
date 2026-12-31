"""Diet of a recipe, derived from the diets of its ingredients: the most permissive one
(vegan < vegetarian < pescatarian < meat).
"""
import numpy as np
import pandas as pd

DIETS = ["vegan", "vegetarian", "pescatarian", "omnivore"]
_RANK = {"vegan": 0, "vegetarian": 1, "pescatarian": 2, "meat": 3}


def recipe_diets(ingredient_info: pd.DataFrame, unknown: str = "exclude") -> pd.Series:
    """Diet of every recipe: one of DIETS, or "unknown". Index: recipe id.

    unknown: "exclude" (default) labels a recipe "unknown" if an ingredient of unknown diet could change its label;
             "ignore" drops ingredients of unknown diet.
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
    """Recipe ids of one diet, for Cooccurrence(info, recipe_subset=...).

    inclusive=True (default): "vegetarian" includes the vegan recipes, "pescatarian" both. inclusive=False: exactly this diet.
    """
    if diet not in DIETS:
        raise ValueError(f"diet must be one of {DIETS}")
    labels = recipe_diets(ingredient_info, unknown)
    allowed = DIETS[: DIETS.index(diet) + 1] if inclusive and diet != "omnivore" else [diet]
    return labels.index[labels.isin(allowed)].to_numpy()
