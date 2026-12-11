"""Command line:  echo "line 3 jammed ..." | uv run incident-extract"""

import logging
import sys

from incident_extractor.extractor import extract
from incident_extractor.settings import get_settings


def main() -> None:
    logging.basicConfig(level=get_settings().log_level)
    print(extract(sys.stdin.read()).model_dump_json(indent=2))
