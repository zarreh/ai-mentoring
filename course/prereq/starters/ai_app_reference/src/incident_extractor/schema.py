"""The data contract: what an incident report looks like."""

from typing import Literal

from pydantic import BaseModel, Field


class IncidentReport(BaseModel):
    """A structured incident report extracted from a free-text shift note."""

    summary: str = Field(description="One-sentence summary of the main incident")
    category: Literal["equipment", "safety", "supply", "process", "other"] = Field(
        description="Best-fit category"
    )
    severity: Literal[1, 2, 3, 4, 5] = Field(description="1 = trivial, 5 = critical")
    location: str | None = Field(description="Where it happened, or null if not stated")
    action_items: list[str] = Field(description="Follow-up actions mentioned or clearly implied")
    needs_followup: bool = Field(description="True if someone must act before normal operations resume")
