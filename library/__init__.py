"""Code shared by the preprocessing and analysis notebooks and scripts.

From a notebook in analysis/ or preprocessing/:

    import sys
    sys.path.append("..")
    from library import Cooccurrence, load_ingredient_info
"""
from library.cooccurrence import Cooccurrence, cooccurrence_graph, drop_low_degree, shared_recipes, significant_links
from library.diet import DIETS, diet_subset, recipe_diets
from library.dishes import DISH_TYPES, dish_types
from library.data import DATA_DIR, ROOT, load_graph, load_ingredient_info, load_ingredients, load_recipes, load_embeddings
from library.measures import knn_curve, measures
from library.nutrition import load_usda, match_usda, nutrition_similarity
from library.randomisation import configuration_model, erdos_renyi, randomise_ingredient_graphs, shuffled_cooccurrences
from library.substitutes import MANUAL_MATCHES, MEAT_FAMILIES, load_recipe1msubs, meat_family, recipe1msubs_pairs
from library.robustness import FRACTIONS, attack, betweenness_order, breakdown_point, degree_order, random_failure
from library.replacements import (matched_percentile, meat_setup, minimal_pairs, paired_neighbours, percentile_of_substitutes,
                                  replacement_scores, run_replacements)
