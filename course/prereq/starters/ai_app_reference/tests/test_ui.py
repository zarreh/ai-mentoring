from pathlib import Path

from streamlit.testing.v1 import AppTest

import incident_extractor.extractor as extractor_module

APP = str(Path(__file__).parents[1] / "streamlit_app.py")


def test_password_gate_blocks_until_correct(monkeypatch):
    monkeypatch.setenv("APP_PASSWORD", "s3cret")
    at = AppTest.from_file(APP).run()
    assert len(at.text_area) == 0  # locked: no note box

    at.text_input[0].input("s3cret").run()
    assert len(at.text_area) == 1


def test_extract_shows_the_report(fake_model, monkeypatch):
    monkeypatch.setattr(extractor_module, "get_structured_model", lambda: fake_model)
    at = AppTest.from_file(APP).run()  # no APP_PASSWORD set: no gate

    at.text_area[0].input("line 3 packaging machine jammed").run()
    at.button[0].click().run()
    assert not at.exception
    assert at.json[0].value and "equipment" in at.json[0].value
