"""HTTP API. Local:  make run-api   then open http://127.0.0.1:8000/docs"""

import logging
from typing import Annotated, Any

from fastapi import Depends, FastAPI
from pydantic import BaseModel, Field

from incident_extractor import __version__
from incident_extractor.extractor import extract, get_structured_model
from incident_extractor.schema import IncidentReport
from incident_extractor.settings import get_settings

logging.basicConfig(level=get_settings().log_level)

app = FastAPI(title="Incident Extractor", version=__version__)


class ExtractRequest(BaseModel):
    note: str = Field(
        min_length=20, max_length=get_settings().max_note_chars, description="Free-text shift note"
    )


@app.get("/health")
def health() -> dict:
    return {"status": "ok", "version": __version__}


@app.post("/extract")
def extract_endpoint(
    req: ExtractRequest, model: Annotated[Any, Depends(get_structured_model)]
) -> IncidentReport:
    # Depends(): FastAPI supplies the model, and tests can swap in a fake with app.dependency_overrides.
    return extract(req.note, model=model)
