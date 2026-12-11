import pytest
from pydantic import ValidationError

from incident_extractor.schema import IncidentReport


def test_valid_report_round_trips(sample_report):
    assert IncidentReport.model_validate(sample_report.model_dump()) == sample_report


@pytest.mark.parametrize(
    "field, bad_value", [("severity", 9), ("category", "weather"), ("action_items", "fix it")]
)
def test_bad_values_are_rejected(sample_report, field, bad_value):
    with pytest.raises(ValidationError):
        IncidentReport.model_validate(sample_report.model_dump() | {field: bad_value})
