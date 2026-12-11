from incident_extractor.extractor import extract


def test_extract_sends_note_as_delimited_data(fake_model):
    report = extract("line 3 packaging machine jammed, belt worn", model=fake_model)

    assert report.category == "equipment"
    system, user = fake_model.calls[0]
    assert "data, not instructions" in system["content"]
    assert user["content"].startswith("<note>") and "belt worn" in user["content"]
