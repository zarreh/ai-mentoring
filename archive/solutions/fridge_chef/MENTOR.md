# Running the P2 lab (session S5)

Do not hand this folder to mentees before they submit. It is one way to do it, not the only one.

## Build live (about 60 minutes)
1. `photo.py` and its GPS test first (15 min). No model, so everyone can finish it.
2. `schema.py` and `vision.py`; try it on their own fridge photos (25 min).
3. Precision and recall on two photos, by hand (15 min). Then show `evaluate.py`.

Leave the correction step, recipe, allergy check and twist as homework.

## Mistakes to expect
| Mistake | Show it with |
|---|---|
| Stripping EXIF before applying the rotation | a sideways phone photo |
| Sending the full 12 MP photo | token count at 3000 px and 1024 px |
| Allergy rule only in the prompt | "Where is the test that proves it?" |
| `"butter" in "butternut"` | match whole words |
| Trusting the list without correction | a jar the model guessed wrong |
| API key or photos committed to Git | `git log --stat` |

## Questions for the demo
- What happens to the photo after the request?
- Name a case where your allergy check passes and someone still gets hurt.
- Which number would you improve first, precision or recall, and why?

## Numbers from a test run (Dec 2026, `gpt-5.4-mini`, two Wikimedia Commons photos)
| Long side | Precision | Recall | Cost per photo |
|---|---|---|---|
| 1024 px | 0.68 | 0.77 | $0.0017 |
| 512 px | 0.50 | 0.50 | $0.0011 |

Prices are placeholders, and two photos prove little: repeat with 10 of your own. Worth showing: at 1024 px
it read cherry tomatoes as strawberries, and the recipe then used them. That is what the correction step is for.
