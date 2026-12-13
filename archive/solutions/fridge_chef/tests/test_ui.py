"""AppTest cannot upload files, so these start from a list already found."""

from pathlib import Path

from streamlit.testing.v1 import AppTest

import fridge_chef.recipe
from fridge_chef.schema import Item, Recipe

APP = str(Path(__file__).parents[1] / "streamlit_app.py")
HUMMUS = Recipe(
    title="Quick dip", ingredients_used=["chickpeas", "tahini"], to_buy=[], steps=["Blend."], minutes=10
)


def app_with_items():
    at = AppTest.from_file(APP, default_timeout=30)
    at.session_state["items"] = [Item(name="chickpeas", confidence="high")]
    return at.run()


def click(at, label):
    return next(b for b in at.button if b.label == label).click().run()


def test_password_gate(monkeypatch):
    monkeypatch.setenv("APP_PASSWORD", "s3cret")
    at = AppTest.from_file(APP, default_timeout=30).run()
    assert not at.button
    at.text_input[0].input("s3cret").run()
    assert at.button


def test_a_listed_allergen_blocks_the_recipe(monkeypatch, fake_model):
    monkeypatch.setattr(fridge_chef.recipe, "get_model", lambda: fake_model(HUMMUS))
    at = app_with_items()
    at.multiselect[0].select("sesame").run()
    click(at, "Make a recipe")
    assert not at.exception
    assert "blocked" in at.error[0].value and "tahini" in at.error[0].value
    assert not any(s.value.startswith("Quick dip") for s in at.subheader)


def test_without_the_allergy_it_is_shown_and_the_limit_holds(monkeypatch, fake_model):
    monkeypatch.setenv("MAX_CALLS_PER_SESSION", "1")
    monkeypatch.setattr(fridge_chef.recipe, "get_model", lambda: fake_model(HUMMUS))
    at = click(app_with_items(), "Make a recipe")
    assert any(s.value.startswith("Quick dip") for s in at.subheader)
    click(at, "Make a recipe")
    assert "limit" in at.error[0].value
