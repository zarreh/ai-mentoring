import pytest

from fridge_chef.allergens import find_allergens
from fridge_chef.schema import Recipe


def recipe(*ingredients, steps=("Cook it.",)):
    return Recipe(title="Test", ingredients_used=list(ingredients), to_buy=[], steps=list(steps), minutes=10)


def test_tahini_means_sesame():
    assert find_allergens(recipe("chickpeas", "tahini"), ["sesame"]) == [("sesame", "tahini")]


def test_allergen_hidden_in_a_step_or_typed_loosely():
    assert find_allergens(recipe("pasta", steps=["Top with grated Parmesan."]), ["Dairy"])
    assert find_allergens(recipe("2 eggs"), ["eggs"])
    assert find_allergens(recipe("kiwis"), ["kiwi"])  # not in the table: the word itself


@pytest.mark.parametrize(
    "ingredient", ["peanut butter", "coconut milk", "rice flour", "eggplant", "butternut squash"]
)
def test_no_false_alarm(ingredient):
    assert not find_allergens(recipe(ingredient), ["milk", "wheat", "egg"])


def test_plant_form_still_counts_for_its_own_allergen():
    assert find_allergens(recipe("peanut butter"), ["peanut"])
    assert find_allergens(recipe("almond milk"), ["nuts"])
