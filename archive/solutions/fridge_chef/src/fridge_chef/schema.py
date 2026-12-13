"""The data contracts. Everything the model returns is checked against one of these."""

from typing import Literal

from pydantic import BaseModel, Field


class Item(BaseModel):
    name: str = Field(description="Ingredient name, lower case, singular")
    amount: str | None = Field(default=None, description="Rough amount such as '2' or 'half a jar', or null")
    confidence: Literal["high", "medium", "low"] = Field(description="low if you are guessing")


class FridgeContents(BaseModel):
    """Food ingredients visible in a photo."""

    items: list[Item]


class Preferences(BaseModel):
    diet: Literal["no restriction", "vegetarian", "vegan", "pescatarian"] = "no restriction"
    allergies: list[str] = []
    max_minutes: int = Field(default=30, ge=10, le=180)


class Recipe(BaseModel):
    """One recipe that can be cooked from the ingredients."""

    title: str
    ingredients_used: list[str]
    to_buy: list[str] = Field(description="Things needed that are not in the list; keep it short")
    steps: list[str]
    minutes: int
