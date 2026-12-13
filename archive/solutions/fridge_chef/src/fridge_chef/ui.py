"""Streamlit UI, kept thin. The photo is held in memory only and never written to disk."""

import hmac

import streamlit as st

from fridge_chef.allergens import SYNONYMS, find_allergens
from fridge_chef.photo import PhotoError, prepare_photo
from fridge_chef.recipe import make_recipe
from fridge_chef.schema import Item, Preferences
from fridge_chef.settings import get_settings
from fridge_chef.vision import find_ingredients


def gate(settings) -> None:
    if settings.app_password is None:
        return
    typed = st.text_input("Password", type="password")
    if not hmac.compare_digest(typed.encode(), settings.app_password.get_secret_value().encode()):
        st.info("Enter the password to use the app.")
        st.stop()


def allow_call(settings) -> bool:
    used = st.session_state.get("calls", 0)
    if used >= settings.max_calls_per_session:
        st.error("Call limit reached for this session.")
        return False
    st.session_state["calls"] = used + 1
    return True


def main() -> None:
    settings = get_settings()
    st.set_page_config(page_title="Fridge Chef", page_icon="🥕")
    st.title("Fridge Chef")
    st.caption(
        "Your photo is sent to a hosted model (OpenAI) and is not saved by this app. "
        "The allergy check can miss things: always read the labels."
    )
    gate(settings)

    source = st.radio("Photo from", ["Upload", "Camera"], horizontal=True)
    if source == "Upload":
        upload = st.file_uploader("A fridge or pantry shelf", type=["jpg", "jpeg", "png"])
    else:
        upload = st.camera_input("Take a photo")

    if st.button("Find ingredients", disabled=upload is None) and allow_call(settings):
        try:
            photo = prepare_photo(upload.getvalue(), settings.max_upload_mb, settings.max_image_side)
        except PhotoError as error:
            st.error(str(error))
        else:
            with st.spinner("Looking..."):
                st.session_state["items"] = find_ingredients(photo).items
            st.session_state.pop("recipe", None)

    if "items" not in st.session_state:
        return

    st.subheader("Check the list")
    st.write("Fix mistakes, add or delete rows, and tick what expires soon.")
    rows = [
        {
            "name": i.name,
            "amount": i.amount,
            "sure?": "not sure" if i.confidence == "low" else "yes",
            "use first": False,
        }
        for i in st.session_state["items"]
    ]
    edited = st.data_editor(rows, num_rows="dynamic", disabled=["sure?"], width="stretch", key="editor")

    diet = st.selectbox("Diet", ["no restriction", "vegetarian", "vegan", "pescatarian"])
    allergies = st.multiselect("Allergies", list(SYNONYMS))
    other = st.text_input("Other allergies (comma separated)")
    minutes = st.slider("Minutes available", 10, 180, 30, step=5)
    prefs = Preferences(
        diet=diet, allergies=allergies + [a for a in other.split(",") if a.strip()], max_minutes=minutes
    )

    kept = [row for row in edited if (row.get("name") or "").strip()]
    if st.button("Make a recipe", disabled=not kept) and allow_call(settings):
        items = [Item(name=r["name"], amount=r.get("amount"), confidence="high") for r in kept]
        with st.spinner("Cooking..."):
            st.session_state["recipe"] = make_recipe(
                items, prefs, [r["name"] for r in kept if r.get("use first")]
            )

    recipe = st.session_state.get("recipe")
    if recipe is None:
        return
    hits = find_allergens(recipe, prefs.allergies)  # <- checked on every rerun, so a new allergy re-checks
    if hits:
        found = ", ".join(f"{word} ({allergy})" for allergy, word in hits)
        st.error(f"Recipe blocked: it mentions {found}. Press the button to try another.")
        return
    st.subheader(f"{recipe.title} ({recipe.minutes} minutes)")
    if recipe.minutes > prefs.max_minutes:
        st.warning("This takes longer than the time you gave.")
    st.write("**Use:** " + ", ".join(recipe.ingredients_used))
    st.write("**Buy:** " + (", ".join(recipe.to_buy) or "nothing"))
    for number, step in enumerate(recipe.steps, 1):
        st.write(f"{number}. {step}")


if __name__ == "__main__":
    main()
