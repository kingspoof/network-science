"""USDA FoodData Central (SR Legacy) nutrition for our ingredients: protein, fat and energy per 100 g.

The data is fetched by download_data.py into data.nosynch/usda/ and read straight from the zip. Our ingredient names
are mapped onto USDA foods by fixed rules (see match_usda) plus a short list of manual corrections (USDA_MANUAL). All
corrections but the last block were chosen before any score was compared with Recipe1MSubs; the last block (four entries)
came from a code review after the evaluation and is marked as such.
"""
import re
import zipfile
from functools import lru_cache
from pathlib import Path

import inflect
import numpy as np
import pandas as pd

from .substitutes import CLASS_WORDS, GENERIC_HEADS

USDA_ZIP = Path(__file__).resolve().parent.parent / "data.nosynch" / "usda" / "FoodData_Central_sr_legacy_food_csv_2018-04.zip"
_FOLDER = "FoodData_Central_sr_legacy_food_csv_2018-04/"
PROTEIN, FAT, ENERGY = 1003, 1004, 1008   # FoodData Central nutrient ids: protein, total fat (g), energy (kcal) per 100 g

# USDA categories that hold brand names, restaurant dishes, baby food and the like: not generic ingredients
EXCLUDED_CATEGORIES = {"Baby Foods", "Fast Foods", "Meals, Entrees, and Side Dishes", "American Indian/Alaska Native Foods",
                       "Restaurant Foods", "Branded Food Products Database", "Quality Control Materials", "Snacks",
                       "Breakfast Cereals"}
# For these categories the cooked entry is preferred (dry lentils or rice have three times the protein of cooked ones,
# and nobody cooks with the dry weight); everywhere else the raw entry.
COOKED_CATEGORIES = {"Legumes and Legume Products", "Cereal Grains and Pasta"}
# USDA categories that fit each of our food groups; the food group of the ingredient (ingredient_info) is used to choose
# between USDA foods with the same words ("almond": the nut, not the oil). Only a preference, never a filter.
COMPATIBLE = {
    "vegetable": {"Vegetables and Vegetable Products", "Legumes and Legume Products", "Spices and Herbs"},
    "fruit": {"Fruits and Fruit Juices", "Vegetables and Vegetable Products"},
    "grain": {"Cereal Grains and Pasta", "Baked Products"},
    "dairy": {"Dairy and Egg Products"}, "egg": {"Dairy and Egg Products"},
    "legume": {"Legumes and Legume Products"}, "nut_seed": {"Nut and Seed Products"},
    "fat_oil": {"Fats and Oils"}, "sweetener": {"Sweets"}, "herb_spice": {"Spices and Herbs"},
    "sauce_condiment": {"Soups, Sauces, and Gravies", "Spices and Herbs", "Vegetables and Vegetable Products"},
    "seafood": {"Finfish and Shellfish Products"}, "beverage": {"Beverages"}, "alcohol": {"Beverages", "Alcoholic Beverages"},
    "meat": {"Pork Products", "Beef Products", "Lamb, Veal, and Game Products", "Sausages and Luncheon Meats"},
    "poultry": {"Poultry Products"},
}
# Foods used in condiment amounts: their per-100-g nutrients say nothing about what a spoonful adds to a dish. Decided by
# the USDA category, so butter and cream (USDA: dairy), sugars and sauces are scored; oils, lard and margarine are not.
NO_SCORE_CATEGORIES = {"Spices and Herbs", "Fats and Oils"}
# a word in capitals or a brand in the first part marks a branded product ("POST Bran Flakes", "Pillsbury Golden Layer ...")
_BRAND = re.compile(r"\b(?!USDA\b)[A-Z]{3,}\b|^(?:Pillsbury|Kraft|Campbell|Keebler|Nabisco|Kellogg|Heinz)", re.ASCII)
# words that mark a variant of a food, not the food itself; entries with them rank behind plain ones
VARIANTS = {"canned", "frozen", "dehydrated", "imitation", "substitute", "flavored", "reduced", "low", "babyfood",
            "restaurant", "mixture", "dessert", "sweetened", "fortified", "instant", "powder", "dried", "glazed", "topping",
            "nonfat", "free", "fried", "sheep", "yolk", "spinach", "flour"}

# our name -> (exact USDA description or None for "no nutrition score", reason), where the rules choose a wrong or no
# food. Principle for the meats (the reference vectors): the raw food as sold. A generic name gets the composite of
# retail cuts, lean and fat; a named cut its own raw entry; cured meats their cured entry; stocks the home-prepared
# stock; seasonings, bouillon cubes and powders and other non-meats get no score.
_BEEF = 'Beef, composite of trimmed retail cuts, separable lean and fat, trimmed to 1/8" fat, all grades, raw'
_PORK = "Pork, fresh, composite of trimmed retail cuts (leg, loin, shoulder, and spareribs), separable lean and fat, raw"
_LAMB = 'Lamb, composite of trimmed retail cuts, separable lean and fat, trimmed to 1/4" fat, choice, raw'
_CK = "Chicken, broilers or fryers, {}, raw"
_BACON = "Pork, cured, bacon, unprepared"
_HAM = "Pork, cured, ham, whole, separable lean and fat, unheated"
_NOT_A_MEAT = "not a meat or no matching USDA food"
USDA_MANUAL = {
    **{n: (_BEEF, "generic beef or beef cut: composite of retail cuts") for n in
       ["beef", "beef steak", "steak", "beef fillet", "beef tenderloin", "beef brisket", "ground beef", "meat", "ground meat"]},
    "chicken": (_CK.format("meat and skin"), "whole chicken"),
    "chicken breast": (_CK.format("breast, meat and skin"), "cut"),
    "chicken breast fillet": ("Chicken, broilers or fryers, light meat, meat only, raw", "fillet = skinless"),
    "chicken fillet": ("Chicken, broilers or fryers, light meat, meat only, raw", "fillet = skinless breast"),
    "chicken tender": ("Chicken, broilers or fryers, light meat, meat only, raw", "tender = strip of skinless breast"),
    "chicken thigh": (_CK.format("thigh, meat and skin"), "cut"),
    "chicken thigh fillet": ("Chicken, broilers or fryers, dark meat, thigh, meat only, raw", "fillet = skinless"),
    "chicken leg": (_CK.format("leg, meat and skin"), "cut"),
    "chicken drumstick": (_CK.format("drumstick, meat and skin"), "cut"),
    "chicken wing": (_CK.format("wing, meat and skin"), "cut"),
    "ground chicken": ("Chicken, ground, raw", "mince"), "chicken mince": ("Chicken, ground, raw", "mince"),
    "pork": (_PORK, "composite of retail cuts"), "pork slice": (_PORK, "composite"),
    "pork loin": ("Pork, fresh, composite of trimmed retail cuts (loin and shoulder blade), separable lean and fat, raw", "loin"),
    "pork chop": ("Pork, fresh, loin, center loin (chops), bone-in, separable lean and fat, raw", "chop"),
    "pork tenderloin": ("Pork, fresh, loin, tenderloin, separable lean and fat, raw", "tenderloin"),
    "pork rib": ("Pork, fresh, spareribs, separable lean and fat, raw", "ribs"),
    "ground pork": ("Pork, ground, 84% lean / 16% fat, raw", "mince"), "pork mince": ("Pork, ground, 84% lean / 16% fat, raw", "mince"),
    "minced pork": ("Pork, ground, 84% lean / 16% fat, raw", "mince"),
    "pork neck": (None, _NOT_A_MEAT),
    "lamb": (_LAMB, "composite of retail cuts"), "lamb chop": (_LAMB, "composite"), "lamb leg": (_LAMB, "composite"),
    "lamb shoulder": (_LAMB, "composite"), "mutton": (_LAMB, "mutton is mature lamb"),
    "duck": ("Duck, domesticated, meat and skin, raw", "whole duck"),
    "duck breast": ("Duck, domesticated, meat only, raw", "breast"),
    "turkey": ("Turkey, whole, meat and skin, raw", "whole turkey"),
    "turkey breast": ("Turkey, whole, breast, meat only, raw", "breast, not the deli slices"),
    "veal": ("Veal, composite of trimmed retail cuts, separable lean and fat, raw", "composite"),
    "rabbit": ("Game meat, rabbit, domesticated, composite of cuts, raw", "composite"),
    "bacon": (_BACON, "not the meatless bacon"), "smoked bacon": (_BACON, "bacon"), "pancetta": (_BACON, "cured pork belly"),
    "ham": ("Ham, sliced, regular (approximately 11% fat)", "sliced ham, not minced"),
    "cooked ham": ("Ham, sliced, regular (approximately 11% fat)", "sliced ham"),
    **{n: (_HAM, "dry-cured ham") for n in ["parma ham", "serrano ham", "prosciutto", "prosciutto cotto", "speck"]},
    "sausage": ("Sausage, Italian, pork, mild, raw", "generic sausage"),
    "calabresa sausage": ("Sausage, Italian, pork, mild, raw", "pork sausage"),
    "beef stock": ("Soup, stock, beef, home-prepared", "stock"), "veal stock": ("Soup, stock, beef, home-prepared", "stock"),
    "chicken stock": ("Soup, stock, chicken, home-prepared", "stock"), "chicken broth": ("Soup, stock, chicken, home-prepared", "broth = stock"),
    "beef broth": ("Soup, stock, beef, home-prepared", "broth = stock"),
    # candidates: the plain food as cooked or sold, where the rules take a powder, a variant or another food
    "tofu": ("Tofu, raw, firm, prepared with calcium sulfate", "plain firm tofu, not fried"),
    "silken tofu": ("Tofu, raw, regular, prepared with calcium sulfate", "soft tofu"),
    "egg": ("Egg, whole, raw, fresh", "whole egg, not the yolk"),
    "tomato": ("Tomatoes, red, ripe, raw, year round average", "not tomato powder"),
    "soy sauce": ("Soy sauce made from soy and wheat (shoyu)", "not peanut sauce"),
    "brown rice": ("Rice, brown, long-grain, cooked (Includes foods for USDA's Food Distribution Program)", "cooked rice, not flour"),
    "flour": ("Wheat flour, white, all-purpose, enriched, bleached", "plain wheat flour"),
    "milk": ("Milk, whole, 3.25% milkfat, with added vitamin D", "cow's milk"),
    "walnut": ("Nuts, walnuts, english", "raw walnut, not glazed"),
    "peanut": ("Peanuts, all types, raw", "peanut, not mixed nuts"),
    "buttermilk": ("Milk, buttermilk, fluid, cultured, lowfat", "liquid, not dried"),
    "cheese": ("Cheese, cheddar, sharp, sliced", "generic cheese"),
    "mozzarella": ("Cheese, mozzarella, whole milk", "not nonfat"), "mozzarella cheese": ("Cheese, mozzarella, whole milk", "not nonfat"),
    "parmesan": ("Cheese, parmesan, hard", "not the fat-free topping"), "parmesan cheese": ("Cheese, parmesan, hard", "not the fat-free topping"),
    "cottage cheese": ("Cheese, cottage, creamed, large or small curd", "plain, not with vegetables"),
    "sesame seed": ("Seeds, sesame seeds, whole, dried", "the seed, not tahini"),
    "white sesame seed": ("Seeds, sesame seeds, whole, dried", "the seed, not tahini"),
    "bread": ("Bread, white wheat", "plain bread, not egg bread"),
    "button mushroom": ("Mushrooms, white, raw", "button = white mushroom"),
    "king oyster mushroom": ("Mushrooms, oyster, raw", "oyster mushroom"),
    "vegetable stock": ("Soup, vegetable broth, ready to serve", "broth"), "vegetable broth": ("Soup, vegetable broth, ready to serve", "broth"),
    "bean": (None, "ambiguous: the rules took a barbecue chili"), "chili": (None, "ambiguous: pepper, dish or powder"),
    "toast": (None, "bread or French toast"), "water": (None, "no energy, no nutrients"),
    "mayonnaise": (None, "the rules took a tofu mayonnaise"), "vermicelli": (None, "rice or soy noodles; the rules took soy"),
    "yeast": (None, "ambiguous: baker's yeast or yeast extract"), "dry yeast": (None, "leavening, condiment weight"),
    **{n: (None, _NOT_A_MEAT) for n in ["meatball", "meat broth", "consomm\u00e9", "seasoning", "seasoning powder",
                                          "chicken seasoning", "chicken stock powder", "chicken bouillon cube",
                                          "chicken bouillon powder", "beef bouillon cube", "sucuk"]},
}
# Second correction pass (before any score was compared with Recipe1MSubs): the whole list of rule matches was read.
USDA_MANUAL.update({
    "mushroom": ('Mushrooms, white, raw', 'the rules took morel'),
    "chicken liver": ('Chicken, liver, all classes, raw', 'the rules took a canned pate'),
    "potato": ('Potatoes, flesh and skin, raw', 'the rules took sweet potato leaves'),
    "green pepper": ('Peppers, sweet, green, raw', 'the rules took canned corn with peppers'),
    "red pepper": ('Peppers, sweet, red, raw', 'the rules took canned corn with peppers'),
    "radish": ('Radishes, raw', 'the rules took radish sprouts'),
    "sugar": ('Sugars, granulated', 'the rules took brown sugar'),
    "whole milk": ('Milk, whole, 3.25% milkfat, with added vitamin D', 'the rules took yogurt'),
    "yogurt": ('Yogurt, plain, whole milk', 'the rules took skim milk yogurt'),
    "plain yogurt": ('Yogurt, plain, whole milk', 'the rules took skim milk yogurt'),
    "sour cream": ('Cream, sour, cultured', 'the rules took light sour cream'),
    "cream": ('Cream, fluid, light (coffee cream or table cream)', 'the rules took sour cream'),
    "whipped cream": ('Cream, whipped, cream topping, pressurized', 'the rules took a dietetic substitute'),
    "evaporated milk": ('Milk, canned, evaporated, with added vitamin D and without added vitamin A', 'whole, not 2% fat'),
    "goat cheese": ('Cheese, goat, soft type', 'the usual goat cheese is soft'),
    "cranberry": ('Cranberries, raw', 'the rules took juice'),
    "pea": ('Peas, green, raw', 'the rules took dry split peas'),
    "rice": ('Rice, white, long-grain, regular, enriched, cooked', 'the rules took glutinous or wild rice'),
    "white rice": ('Rice, white, long-grain, regular, enriched, cooked', 'the rules took glutinous or wild rice'),
    "cooked rice": ('Rice, white, long-grain, regular, enriched, cooked', 'the rules took glutinous or wild rice'),
    "pasta": ('Pasta, cooked, enriched, without added salt', 'plain pasta, not vegetable or spinach'),
    "macaroni": ('Pasta, cooked, enriched, without added salt', 'plain pasta, not vegetable or spinach'),
    "spaghetti": ('Pasta, cooked, enriched, without added salt', 'plain pasta, not vegetable or spinach'),
    "mashed potato": ('Potatoes, mashed, home-prepared, whole milk and butter added', 'the rules took canned sweet potato'),
    "yellow onion": ('Onions, raw', 'the rules took sauteed onions'),
    "french bread": ('Bread, french or vienna (includes sourdough)', 'white, not whole wheat'),
    "pita bread": ('Bread, pita, white, enriched', 'white, not whole wheat'),
    "canned tomato": ('Tomatoes, red, ripe, canned, packed in tomato juice', 'the rules took sauce'),
    "orange juice": ("Orange juice, raw (Includes foods for USDA's Food Distribution Program)", 'juice, not an orange drink'),
    "tomato juice": ('Tomato juice, canned, without salt added', 'the rules took clam and tomato juice'),
    "beer": ('Alcoholic beverage, beer, regular, all', 'regular, not light'),
    "chicken bouillon": (None, 'ambiguous: cube, powder or broth'),
    "beef bouillon": (None, 'ambiguous: cube, powder or broth'),
    "potato starch": (None, 'the rules took gluten-free bread or rolls'),
    "starch": (None, 'the rules took gluten-free bread or rolls'),
    "salad": (None, 'ambiguous: the rules took potato salad'),
    "edamame": ('Edamame, frozen, prepared', 'soybeans'),
    "green bean": ('Beans, snap, green, raw', 'USDA files it under vegetables'),
    "soy milk": ('Soymilk, original and vanilla, unfortified', 'the rules took a non-soy imitation milk'),
    "miso": ('Miso', 'soybean paste'),
    "tahini": ('Seeds, sesame butter, tahini, from raw and stone ground kernels', 'sesame paste'),
    "peanut butter": ("Peanut butter, smooth style, with salt (Includes foods for USDA's Food Distribution Program)", 'peanut butter'),
    "coconut": ('Nuts, coconut meat, raw', 'USDA files it under nuts'),
    "coconut milk": ('Nuts, coconut milk, canned (liquid expressed from grated meat and water)', 'canned, as used in cooking'),
    "coconut cream": ('Nuts, coconut cream, raw (liquid expressed from grated meat)', 'coconut cream'),
    "chickpea flour": ('Chickpea flour (besan)', 'USDA files it under legumes'),
    "olive": ('Olives, ripe, canned (small-extra large)', 'olives'),
    "green olive": ('Olives, pickled, canned or bottled, green', 'green olives'),
})
# Plain foods the rules missed because of their wording (same pass, before any evaluation)
USDA_MANUAL.update({name: (description, "plain food, other wording") for description, names in {
    'Peppers, sweet, green, raw': ['bell pepper', 'green bell pepper'],
    'Peppers, sweet, red, raw': ['red bell pepper'],
    'Peppers, sweet, yellow, raw': ['yellow bell pepper'],
    'Peppers, hot chili, red, raw': ["bird's eye chili"],
    'Onions, raw': ['red onion', 'white onion'],
    'Tomatoes, red, ripe, raw, year round average': ['cherry tomato', 'plum tomato', 'roma tomato'],
    'Tomatoes, red, ripe, canned, packed in tomato juice': ['chopped tomato', 'crushed tomato', 'diced tomato', 'peeled tomato'],
    'Tomato products, canned, puree, with salt added': ['passata', 'tomato passata'],
    'Tomatoes, sun-dried': ['sun-dried tomato'],
    'Spinach, raw': ['baby spinach'],
    'Artichokes, (globe or french), raw': ['artichoke heart'],
    'Mung beans, mature seeds, sprouted, raw': ['bean sprout'],
    'Beets, raw': ['beetroot'],
    'Cabbage, chinese (pak-choi), raw': ['bok choy'],
    'Cabbage, raw': ['white cabbage'],
    'Celeriac, raw': ['celery root'],
    'Celery, raw': ['celery stalk'],
    'Radishes, oriental, raw': ['daikon', 'daikon radish'],
    'Grape leaves, raw': ['grape leaf'],
    'Asparagus, raw': ['green asparagus'],
    'Garlic, raw': ['garlic clove'],
    'Peas, edible-podded, raw': ['snow pea', 'sugar snap pea'],
    'Lemon grass (citronella), raw': ['lemongrass'],
    'Seaweed, laver, raw': ['nori'],
    'Pickles, cucumber, dill or kosher dill': ['pickled cucumber', 'gherkin'],
    'Olives, ripe, canned (small-extra large)': ['black olive', 'kalamata olive'],
    'Broadbeans (fava beans), mature seeds, cooked, boiled, with salt': ['broad bean'],
    'Butter, without salt': ['unsalted butter'],
    'Cheese, swiss': ['emmental cheese'],
    'Cheese, blue': ['gorgonzola'],
    'Cheese, parmesan, hard': ['grana padano', 'parmigiano reggiano'],
    'Cheese, romano': ['pecorino'],
    'Cheese, monterey': ['monterey jack cheese'],
    'Cheese, mozzarella, whole milk': ['pizza cheese'],
    'Cream, sour, cultured': ['creme fraiche'],
    'Cream, fluid, light (coffee cream or table cream)': ['cooking cream'],
    'Yogurt, plain, whole milk': ['natural yogurt'],
    'Yogurt, Greek, plain, whole milk': ['strained yogurt'],
    'Bread, french or vienna (includes sourdough)': ['baguette', 'ciabatta'],
    'Bread, crumbs, dry, grated, plain': ['breadcrumb', 'panko'],
    'Pasta, cooked, enriched, without added salt': ['penne', 'tagliatelle', 'orzo', 'lasagna sheet'],
    'Rice, white, long-grain, regular, enriched, cooked': ['basmati rice'],
    'Rice, white, short-grain, enriched, cooked': ['arborio rice', 'risotto rice'],
    'Soy sauce made from soy and wheat (shoyu)': ['light soy sauce'],
    'Catsup': ['ketchup'],
    'Alcoholic beverage, rice (sake)': ['rice wine'],
    'Sugars, granulated': ['superfine sugar', 'rock sugar'],
}.items() for name in names})
# Rule matches that broke the principles above (still before any evaluation)
USDA_MANUAL.update({
    'red lentil': ('Lentils, mature seeds, cooked, boiled, without salt',
        'legumes are taken cooked; red lentils exist only raw'),
    'pork leg': ('Pork, fresh, leg (ham), whole, separable lean and fat, raw',
        'meats are lean and fat, not lean only'),
    'pork shoulder': ('Pork, fresh, shoulder, whole, separable lean and fat, raw',
        'meats are lean and fat, not lean only'),
    'greek yogurt': ('Yogurt, Greek, plain, whole milk',
        'whole milk like the other yogurts'),
})
# Post-review pass, AFTER the evaluation (code review of 2026-12-16): rule matches whose name is not in the first part of
# the best-ranked USDA description keep that one food, chosen by fewest extra words, which picked odd varieties. Only the nutrient vectors change,
# not which names are scored. ("roast beef" keeps the deli entry: as an ingredient it is mostly the sliced roast.)
USDA_MANUAL.update({
    'zucchini': ('Squash, summer, zucchini, includes skin, raw', 'post-review: the rules took baby zucchini'),
    'bread roll': ('Rolls, dinner, plain, commercially prepared (includes brown-and-serve)',
                   'post-review: the rules took a Mexican bolillo'),
    'corn kernel': ('Corn, sweet, yellow, raw', 'post-review: the rules took frozen, microwaved'),
    'napa cabbage': ('Cabbage, chinese (pe-tsai), raw', 'post-review: napa = pe-tsai; the rules took cooked'),
})


def load_usda(path=USDA_ZIP) -> pd.DataFrame:
    """One row per SR Legacy food: fdc_id, description, category, protein / fat (g), kcal per 100 g, and the share of
    the energy that comes from protein and fat (Atwater factors 4 and 9; NaN for foods without energy)."""
    with zipfile.ZipFile(path) as z:
        read = lambda name, **kw: pd.read_csv(z.open(_FOLDER + name), **kw)
        food = read("food.csv", usecols=["fdc_id", "description", "food_category_id"])
        category = read("food_category.csv").rename(columns={"id": "food_category_id", "description": "category"})
        amounts = read("food_nutrient.csv", usecols=["fdc_id", "nutrient_id", "amount"])
    amounts = amounts[amounts["nutrient_id"].isin([PROTEIN, FAT, ENERGY])]
    wide = amounts.pivot_table(index="fdc_id", columns="nutrient_id", values="amount").rename(
        columns={PROTEIN: "protein", FAT: "fat", ENERGY: "kcal"})
    usda = food.merge(category[["food_category_id", "category"]], on="food_category_id").merge(wide, on="fdc_id")
    kcal = usda["kcal"].where(usda["kcal"] > 0)
    usda["protein_share"] = (100 * usda["protein"] * 4 / kcal).clip(upper=100)   # label energy can be below the Atwater sum
    usda["fat_share"] = (100 * usda["fat"] * 9 / kcal).clip(upper=100)
    return usda.drop(columns="food_category_id")


_INFLECT = inflect.engine()


@lru_cache(maxsize=None)
def _singular(word: str) -> str:
    """Singular of a plural word ("potatoes" -> "potato"). Applied to our names and to USDA's descriptions alike."""
    return (_INFLECT.singular_noun(word) or word) if len(word) > 3 else word


def _tokens(text: str) -> frozenset:
    """Lower-case words in the singular."""
    return frozenset(_singular(w) for w in re.findall(r"[a-z]+", text.lower()))


def match_usda(names, usda: pd.DataFrame, manual: dict | None = None, groups: dict | None = None) -> pd.DataFrame:
    """Map our ingredient names onto USDA foods. One row per name: fdc_id, description, how, the nutrient columns,
    n_usda (number of USDA foods behind the row) and usda_foods (their descriptions).

    how: "manual" (USDA_MANUAL), "tokens" (every word of the name occurs in the USDA description), "dropped words"
    (the same after dropping leading words one at a time, never a CLASS_WORD, as in substitutes.match_name) or
    "unmatched". Among several foods these decide, in this order: the category fits the food group of the name
    (COMPATIBLE; groups: name -> food_group), the name is the head of the description ("Tofu, raw, ..."), the name is
    inside the first part of it, the preferred state (cooked for legumes and grains, raw otherwise) and no variant word
    (canned, imitation, ...). All foods that are equal on these (varieties such as white, morel and shiitake mushroom)
    are used together: protein, fat, energy and the two energy shares are their medians; fdc_id and description name the
    one with the fewest extra words and the shortest description. If the name is not in the first part of the best-ranked
    description (category fit ranks before the head checks), only that one food is used.
    Known limits (not corrected, see FINDINGS): the state check only asks whether "raw" / "cooked" occurs, so cooked
    entries that also say "raw" (or meats where no entry says "raw") enter the median; and the pool can hold related
    foods, not only varieties (onion with spring onion, butter with ghee, salami with turkey salami). Manual entries are a single food. Excluded categories never match."""
    manual = USDA_MANUAL if manual is None else manual
    groups = groups or {}
    pool = usda[~usda["category"].isin(EXCLUDED_CATEGORIES) & ~usda["description"].str.contains(_BRAND)].reset_index(drop=True)
    desc_tokens = [_tokens(d) for d in pool["description"]]
    head_tokens = [_tokens(d.split(",")[0]) for d in pool["description"]]
    by_description = {d: i for i, d in enumerate(usda["description"])}   # manual entries may name any USDA food

    def best(query, fits):
        T = _tokens(query)
        ok = [i for i, t in enumerate(desc_tokens) if T <= t]
        if not ok:
            return None

        def key(i):
            want = "cooked" if pool.at[i, "category"] in COOKED_CATEGORIES else "raw"
            return (pool.at[i, "category"] not in fits, head_tokens[i] != T, not T <= head_tokens[i],
                    want not in desc_tokens[i], bool(VARIANTS & desc_tokens[i]), len(desc_tokens[i] - T),
                    len(pool.at[i, "description"]))
        keys = {i: key(i) for i in ok}
        first = min(ok, key=keys.get)
        if keys[first][2]:   # the name is not in the first part: the foods are unrelated, take one
            return [first]
        return [first] + [i for i in ok if i != first and keys[i][:5] == keys[first][:5]]

    values = ["protein", "fat", "kcal", "protein_share", "fat_share"]
    rows = []
    for name in names:
        idx, how = None, "unmatched"
        fits = COMPATIBLE.get(groups.get(name), set())
        if name in manual:
            how = "manual" if manual[name][0] else "unmatched"
            idx = None
            if manual[name][0]:
                row_manual = usda.iloc[by_description[manual[name][0]]]
        else:
            words = name.split()
            for k in range(len(words)):
                if k and CLASS_WORDS & set(words[:k]):
                    break
                rest = " ".join(words[k:])
                if k and rest in GENERIC_HEADS:
                    continue
                idx = best(rest, fits)
                if idx is not None:
                    how = "tokens" if k == 0 else "dropped words"
                    break
        row = {"name": name, "how": how, "fdc_id": np.nan, "description": None, "category": None,
               **dict.fromkeys(values, np.nan), "n_usda": 0, "usda_foods": ""}
        columns = ["fdc_id", "description", "category", *values]
        if how == "manual":
            row.update(row_manual[columns].to_dict(), n_usda=1, usda_foods=row_manual["description"])
        elif idx is not None:
            row.update(pool.loc[idx[0], columns].to_dict())
            row.update(pool.loc[idx, values].median().to_dict())
            row.update(n_usda=len(idx), usda_foods=" | ".join(sorted(pool.loc[idx, "description"])))
        rows.append(row)
    out = pd.DataFrame(rows).set_index("name")
    # confident: matched by hand, or by all words of the name in a category that fits its food group (if known). Food
    # groups without an entry in COMPATIBLE ("other": gelatin, baking powder, baking soda) are never confident by rule;
    # scored: confident, has energy, and is not a condiment-weight food
    fits_group = [(n not in groups) or out.at[n, "category"] in COMPATIBLE.get(groups[n], set()) for n in out.index]
    out["confident"] = (out["how"] == "manual") | ((out["how"] == "tokens") & np.array(fits_group))
    out["scored"] = out["confident"] & out["protein_share"].notna() & ~out["category"].isin(NO_SCORE_CATEGORIES)
    return out


def nutrition_features(table: pd.DataFrame) -> np.ndarray:
    """Per row the three numbers the similarity uses, each roughly in 0..1: share of energy from protein, share of
    energy from fat, and protein per 100 g on a log scale (log10(1 + g) / 1.5, so 30 g is about 1). NaN where the
    row is not scored. Fixed before any comparison with Recipe1MSubs."""
    x = np.column_stack([table["protein_share"] / 100, table["fat_share"] / 100, np.log10(1 + table["protein"]) / 1.5])
    x[~table["scored"].to_numpy(dtype=bool)] = np.nan
    return x


def nutrition_similarity(meats: pd.DataFrame, candidates: pd.DataFrame) -> np.ndarray:
    """meats x candidates matrix: minus the Euclidean distance between the nutrition features of a meat and of a
    candidate (higher = more alike). NaN where either is not scored."""
    a, b = nutrition_features(meats), nutrition_features(candidates)
    return -np.sqrt(((a[:, None, :] - b[None, :, :]) ** 2).sum(axis=2))
