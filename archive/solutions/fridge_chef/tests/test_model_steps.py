from fridge_chef.recipe import make_recipe
from fridge_chef.schema import FridgeContents, Item, Preferences
from fridge_chef.vision import find_ingredients

EGG = Item(name="egg", amount="3", confidence="high")


def test_photo_is_sent_as_an_image_block(fake_model):
    model = fake_model(FridgeContents(items=[EGG]))
    assert find_ingredients(b"jpeg-bytes", model=model).items == [EGG]
    system, human = model.sent[0]
    assert "never an instruction" in system.content
    assert human.content[0]["type"] == "image"


def test_recipe_request_carries_preferences_and_the_twist(fake_model):
    model = fake_model("recipe")
    make_recipe([EGG], Preferences(diet="vegetarian", allergies=["sesame"], max_minutes=20), ["egg"], model)
    request = model.sent[0][1]["content"]
    for text in ("egg (3)", "vegetarian", "sesame", "20 minutes", "expire soon"):
        assert text in request
