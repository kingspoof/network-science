"""Code shared by the preprocessing and analysis notebooks and scripts.

From a notebook in analysis/ or preprocessing/:

    import sys
    sys.path.append("..")
    from library import Cooccurrence, load_ingredient_info
"""
from library.cooccurrence import Cooccurrence, cooccurrence_graph, drop_low_degree, shared_recipes, significant_links
from library.data import DATA_DIR, ROOT, load_graph, load_ingredient_info, load_ingredients, load_recipes
from library.randomisation import randomise_ingredient_graphs
