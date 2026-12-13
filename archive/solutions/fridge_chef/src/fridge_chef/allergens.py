"""The allergy check, in code. The prompt asks the model to avoid allergens; this does not trust it.

It errs on the side of blocking. It can still miss things (a sauce whose label it cannot see).
"""

import re

from fridge_chef.schema import Recipe

SYNONYMS = {
    "sesame": ["sesame", "tahini", "halva", "hummus", "gomashio", "za'atar"],
    "peanut": ["peanut", "groundnut", "satay"],
    "tree nut": [
        "almond",
        "walnut",
        "cashew",
        "pecan",
        "pistachio",
        "hazelnut",
        "macadamia",
        "marzipan",
        "praline",
        "nutella",
        "pesto",
    ],
    "milk": [
        "milk",
        "butter",
        "buttermilk",
        "cheese",
        "yogurt",
        "yoghurt",
        "cream",
        "ghee",
        "whey",
        "paneer",
        "mozzarella",
        "parmesan",
        "feta",
        "cheddar",
        "ricotta",
        "halloumi",
        "pesto",
    ],
    "egg": ["egg", "mayonnaise", "mayo", "aioli", "meringue"],
    "wheat": [
        "wheat",
        "flour",
        "bread",
        "breadcrumb",
        "pasta",
        "spaghetti",
        "noodle",
        "couscous",
        "semolina",
        "tortilla",
        "cracker",
        "barley",
        "rye",
        "seitan",
        "soy sauce",
    ],
    "soy": ["soy", "soya", "tofu", "tempeh", "edamame", "miso", "tamari"],
    "fish": ["fish", "salmon", "tuna", "cod", "anchovy", "anchovies", "sardine", "worcestershire"],
    "shellfish": [
        "shellfish",
        "shrimp",
        "prawn",
        "crab",
        "lobster",
        "mussel",
        "clam",
        "oyster",
        "scallop",
        "squid",
    ],
}
# What people type, mapped to the keys above
ALIASES = {
    "nut": ["tree nut", "peanut"],
    "nuts": ["tree nut", "peanut"],
    "tree nuts": ["tree nut"],
    "peanuts": ["peanut"],
    "dairy": ["milk"],
    "lactose": ["milk"],
    "eggs": ["egg"],
    "gluten": ["wheat"],
    "soya": ["soy"],
    "seafood": ["fish", "shellfish"],
}
# "peanut butter" holds no dairy and "rice flour" no wheat: keep only the first word
PLANT_FORMS = re.compile(
    r"\b(peanut|almond|cashew|oat|soy|soya|coconut|cocoa|apple)\s+(?:butter|milk|cream)\b"
    r"|\b(rice|corn|chickpea|almond|coconut)\s+(?:flour|noodles?)\b"
)


def find_allergens(recipe: Recipe, allergies: list[str]) -> list[tuple[str, str]]:
    """Return (allergy, matched word) for every hit anywhere in the recipe."""
    text = " \n ".join([recipe.title, *recipe.ingredients_used, *recipe.to_buy, *recipe.steps]).lower()
    plant_free = PLANT_FORMS.sub(lambda m: m.group(1) or m.group(2), text)
    hits = []
    for allergy in (a.strip().lower() for a in allergies if a.strip()):
        for key in ALIASES.get(allergy, [allergy]):
            for word in SYNONYMS.get(key, [key]):
                searched = plant_free if key in ("milk", "wheat") else text
                if re.search(rf"\b{re.escape(word)}(?:e?s)?\b", searched):
                    hits.append((allergy, word))
    return hits
