"""Recipe1MSubs: ingredient substitution pairs from user comments (Fatemi et al. 2023, arXiv:2302.07960).

External ground truth for the meat replacements. download_data.py fetches the three files (train / val / test) into
data.nosynch/recipe1msubs/ and checks their SHA-256 sums. Licence CC BY-NC 4.0: use with attribution, do not
redistribute the raw pairs (data.nosynch/ is git-ignored; commit only aggregated counts).

Each entry is one recipe of Recipe1M (mostly US sites) with one substitution (original, substitute) that a user
reported in a comment. Names are Recipe1M's (e.g. "boneless_skinless_chicken_breast"); recipe1msubs_pairs maps them
onto our ingredient names, and every step of that mapping is recorded in the result.
"""
import pickle

import pandas as pd

from library.data import DATA_DIR

SPLITS = ["train", "val", "test"]

# Names that the automatic matching maps to a wrong ingredient, with the correction and the reason.
MANUAL_MATCHES = {
    "soy_crumbles": ("vegetarian ground meat", "a ground-meat analogue; dropping 'soy' would match the dessert 'crumble'"),
    "veggie_crumbles": ("vegetarian ground meat", "a ground-meat analogue; dropping 'veggie' would match 'crumble'"),
    "pepperoni_slice": ("pepperoni", "dropping 'pepperoni' would match 'slice'"),
    "soy_sausage": ("vegetarian sausage", "a meat-free sausage; dropping 'soy' would match the meat 'sausage'"),
    "green_onion": ("scallion", "dropping 'green' would match the bulb onion"),
    "spring_onion": ("scallion", "dropping 'spring' would match the bulb onion"),
    "half_and_half_cream": ("half and half", "dropping 'half' would match the unrelated 'half cream'"),
    "half_and_half_milk": ("half and half", "dropping 'half and half' would match plain 'milk'"),
    "beef_mince": ("ground beef", "minced beef; dropping 'beef' would match 'mince'"),
}

# match_name never reduces a name to one of these bare nouns by dropping words: "halibut steak" is not beef, "turkey
# cutlet" is not a cutlet of any meat, "chili powder" is not a powder.
GENERIC_HEADS = {"powder", "slice", "roast", "mince", "cutlet", "tenderloin", "fillet", "steak", "bone", "seasoning",
                 "meat", "drumstick", "suet"}
# ... and never drops a word that changes what the ingredient is: "soy sausage" is not a sausage, "vegetable suet" no suet,
# "dairy free cheese" is not cheese, "almond flour" is not flour. State words (fresh, dried, low fat, ...) are dropped.
CLASS_WORDS = {"soy", "veggie", "vegetable", "vegetarian", "vegan", "meatless", "imitation", "mock", "faux", "plant",
               "gluten", "dairy", "lactose", "nut", "egg", "meat", "almond", "coconut", "cashew", "oat"}

# Meat families of the originals, by whole word in our ingredient name ("ham" does not match "hamburger").
# Checked in this order: "ground turkey" is minced meat, "chicken sausage" chicken.
MEAT_FAMILIES = [
    ("minced meat", ("ground", "mince", "minced")),
    ("chicken / turkey", ("chicken", "turkey")),
    ("cured pork", ("bacon", "ham", "pancetta", "prosciutto")),
    ("sausage", ("sausage", "pepperoni", "chorizo", "kielbasa", "salami")),
    ("beef", ("beef", "steak")),
    ("pork", ("pork",)),
    ("lamb", ("lamb", "mutton")),
]


class _NoClasses(pickle.Unpickler):
    """The files only hold lists, dicts, tuples and strings; refuse anything else (a pickle can run code)."""

    def find_class(self, module, name):
        raise pickle.UnpicklingError(f"refusing to load {module}.{name}: Recipe1MSubs should hold plain data only")


def load_recipe1msubs() -> pd.DataFrame:
    """All substitution pairs: split, recipe_id, original, substitute (Recipe1M names), synonyms of the original."""
    rows = []
    for split in SPLITS:
        with open(DATA_DIR / "recipe1msubs" / f"{split}_comments_subs.pkl", "rb") as f:
            for entry in _NoClasses(f).load():
                original, substitute = entry["subs"]
                synonyms = next((group for group in entry["ingredients"] if original in group), [])
                rows.append({"split": split, "recipe_id": entry["id"], "original": original,
                             "substitute": substitute, "synonyms": [s for s in synonyms if s != original]})
    return pd.DataFrame(rows)


def _forms(name):
    """The name and its simple singular forms."""
    out = [name]
    if name.endswith("ies"):
        out.append(name[:-3] + "y")
    if name.endswith(("oes", "ches", "shes")):
        out.append(name[:-2])
    if name.endswith("s"):
        out.append(name[:-1])
    return out


def match_name(raw: str, ours: set, synonyms=()) -> tuple:
    """Map a Recipe1M name onto our ingredient names: (our name or None, how).

    how: "manual" (MANUAL_MATCHES), "exact" (after '_' -> ' ' and lower case, or a singular form), "synonym" (via a
    Recipe1M synonym of the original), or "dropped words" (leading words dropped one at a time, e.g.
    "lean ground beef" -> "ground beef"; the head of an English noun phrase is at its end). Words that change the
    ingredient (CLASS_WORDS) are never dropped, and a name is never reduced to a bare generic noun (GENERIC_HEADS).
    """
    if raw in MANUAL_MATCHES:
        return MANUAL_MATCHES[raw][0], "manual"
    for how, candidates in (("exact", [raw]), ("synonym", list(synonyms))):
        for name in candidates:
            for form in _forms(name.replace("_", " ").strip().lower()):
                if form in ours:
                    return form, how
    for name in [raw, *synonyms]:
        words = name.replace("_", " ").strip().lower().split()
        for k in range(1, len(words)):
            if CLASS_WORDS & set(words[:k]):
                break
            rest = " ".join(words[k:])
            if rest in GENERIC_HEADS:
                continue
            for form in _forms(rest):
                if form in ours and form not in GENERIC_HEADS:
                    return form, "dropped words"
    return None, "unmatched"


def meat_family(name: str) -> str:
    """Meat family of one of our ingredient names (MEAT_FAMILIES), or "other"."""
    words = set(name.split())
    for family, keywords in MEAT_FAMILIES:
        if words & set(keywords):
            return family
    return "other"


def recipe1msubs_pairs(ingredient_info: pd.DataFrame) -> pd.DataFrame:
    """Recipe1MSubs pairs mapped onto our ingredients, with how each name was matched, its diet and food group,
    and the meat family of the original (only for originals that are meat itself: diet meat, food group meat or
    poultry, so stocks and fats like lard are not counted as meat)."""
    pairs = load_recipe1msubs()
    ours = set(ingredient_info["name"])
    diet = dict(zip(ingredient_info["name"], ingredient_info["diet"]))
    group = dict(zip(ingredient_info["name"], ingredient_info["food_group"]))
    for side in ["original", "substitute"]:
        matched = [match_name(raw, ours, syn if side == "original" else ())
                   for raw, syn in zip(pairs[side], pairs["synonyms"])]
        pairs[f"{side}_ours"] = [m for m, _ in matched]
        pairs[f"{side}_how"] = [h for _, h in matched]
        pairs[f"{side}_diet"] = pairs[f"{side}_ours"].map(diet)
        pairs[f"{side}_group"] = pairs[f"{side}_ours"].map(group)
    is_meat = (pairs["original_diet"] == "meat") & pairs["original_group"].isin(["meat", "poultry"])
    pairs["meat_family"] = None
    pairs.loc[is_meat, "meat_family"] = pairs.loc[is_meat, "original_ours"].map(meat_family)
    return pairs
