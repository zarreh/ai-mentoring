# Project 2: Fridge Chef

**Starts Session 4 · due Session 7** · Lives on Streamlit Community Cloud

Notebook 07 (images and OCR) teaches the image part. Finish it before Session 5.

## Goal

A photo of a fridge or pantry goes in, a recipe you could actually cook comes out. The interesting part is everything between: the model will miss things and invent things, and your app has to cope with that safely.

## The flow

```
photo ──> ingredients found ──> YOU correct the list ──> recipe ──> allergy check ──> shown
          (with confidence)                              (diet, allergies, time)
```

## Must have

1. **Photo in:** `st.file_uploader` and `st.camera_input`.
2. **Ingredients out as data:** a Pydantic `FridgeContents` schema with, per item, the name, amount (or null) and confidence. Low confidence is shown as "not sure", never silently trusted.
3. **The user corrects the list** (remove, add, rename) before anything is cooked.
4. **Recipe as data:** title, ingredients used, things to buy, steps, minutes. It respects diet, allergies and available time.
5. **Allergies are checked in your code**, not only in the prompt, with a synonym table (`tahini` means sesame). A match blocks the recipe and says why. The page states that the check can miss things and that labels must be read.
6. **Photo hygiene:** a size limit, downscaled before sending (cheaper), EXIF removed (phone photos carry your GPS location), never saved to disk, and any text inside the photo treated as data rather than instructions.
7. **Public-app protection:** password and per-session call limit, as in notebook 10.
8. **One twist of your own**, built with an AI assistant following T6. For example: a three-day meal plan, a cuisine you care about, "use what expires first", a shopping list export, another language.
9. **Tests** that fake the model, including one proving that a listed allergen blocks the recipe and one proving GPS data is gone after processing.

## Stretch

- Compare two models or two image sizes: accuracy against cost.
- Offer three recipes and let the user choose.
- Ask a follow-up question when the photo is too unclear instead of guessing.
- Voice input with `st.audio_input`: add an item or say the diet out loud, transcribed as in notebook 07b. Show what was heard before using it, and do not keep the recording.

## Evaluate it (required in the README)

Photograph 10 real shelves and write down what is actually in each. Then report:

- **Precision:** of the items the app named, how many were there?
- **Recall:** of the items that were there, how many did it name?
- **Cost and seconds per photo**, at the image size you chose.
- **One failure**, with the photo (check nothing personal is in it) and your explanation.
- One paragraph: where the same pattern, photo in, checked structured data out, would be used in your industry (shelf audits, equipment inspection, safety checks).

## Layout

Start from the reference layout (T4), not from a single script:

```
src/fridge_chef/
  settings.py   schema.py     FridgeContents, Recipe
  photo.py      size check, downscale, strip EXIF        (no model: easy to test)
  vision.py     photo -> FridgeContents
  recipe.py     ingredients + preferences -> Recipe
  allergens.py  synonym table and the check              (no model: easy to test)
  ui.py         Streamlit, thin
tests/   streamlit_app.py   pyproject.toml   Makefile   .env.example
```

## Milestones (make each one an issue)

| # | Issue | By |
|---|---|---|
| 1 | Repo from the reference layout; `make check` green on an empty app | S4 homework |
| 2 | `photo.py` with tests (size, downscale, EXIF) | S5 |
| 3 | Photo to `FridgeContents`, shown in the UI | S5 homework |
| 4 | Correct the list, then generate a recipe | S5 homework |
| 5 | Allergy check with tests; password and call limit; **first deploy** | S5 homework |
| 6 | Your twist, built with an AI assistant, spec in the PR | S6 homework |
| 7 | Evaluation on 10 photos; README; tag `v1.0.0` | S7 |

Deploy at milestone 5, not at the end. Deployment problems are much easier to fix with a small app.

## Submit

Tag `v1.0.0` and open a **Project submission** issue with the app URL, the repository, your precision and recall, cost per photo and one failure. Send the app password to your mentor directly, never in the issue.

## Security and privacy note

Photos are sent to a hosted model: say so on the page. Keep faces, documents and addresses out of your test photos. The allergy check is a safety aid, not a guarantee, and the app must not claim to be one.
