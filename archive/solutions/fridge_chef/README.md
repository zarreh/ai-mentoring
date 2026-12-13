# Fridge Chef (reference answer, mentor only)

A photo of a fridge or pantry goes in, a recipe you can cook comes out.

```bash
cp .env.example .env    # add your key and a password
make install
make check              # no API key needed
make run-ui             # http://localhost:8501
```

| File | Job |
|---|---|
| `photo.py` | size check, rotation, downscale, strip EXIF |
| `vision.py` | photo to `FridgeContents` |
| `recipe.py` | ingredients and preferences to `Recipe`; "use what expires first" is the twist |
| `allergens.py` | synonym table and the check, in code |
| `ui.py` | Streamlit, thin |
| `evaluate.py` | precision, recall, cost and seconds per photo |

**Limits:** the call limit is per browser session, so a reload resets it. Set a monthly usage limit on the
OpenAI key. The allergy check reads only the recipe text: it cannot know what is in a jar.

**Deploy:** Streamlit Community Cloud, main file `streamlit_app.py`, Python 3.12, secrets `OPENAI_API_KEY`
and `APP_PASSWORD`.
