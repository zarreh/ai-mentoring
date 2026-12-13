"""Make course/data/ops_docs/safety_handbook.pdf (a PDF with a real text layer). Run from the repo root."""
import textwrap

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages

matplotlib.rcParams["pdf.fonttype"] = 42          # TrueType, so the text can be extracted

PAGES = [
    ("Northfield Plant Safety Handbook (fictional)", [
        ("Personal protective equipment", "Safety shoes and safety glasses are required everywhere beyond the yellow line. Hearing protection is required in the packaging hall while any line is running. Cut-resistant gloves are required when handling blades or cutting film or belt. Loose clothing, rings and lanyards are not allowed near conveyors."),
        ("Forklifts and pedestrians", "Pedestrians use the green walkways. Make eye contact with the driver before crossing. Forklifts sound the horn at every blind corner and at the Dock B door. The speed limit inside the building is 8 km per hour."),
    ]),
    ("Northfield Plant Safety Handbook (fictional)", [
        ("Reporting near misses", "Write a near miss on the near-miss board at Dock B or tell the shift supervisor before the end of the shift. Include the time, the place and what could have happened. Near misses are reviewed every Friday."),
        ("Fire and evacuation", "If you see flames or heavy smoke, press the nearest fire alarm and leave by the closest exit. The assembly point is the north car park. Do not use the lift. Supervisors take a roll call and report missing people to the fire service."),
    ]),
]

with PdfPages("course/data/ops_docs/safety_handbook.pdf") as pdf:
    for title, sections in PAGES:
        fig = plt.figure(figsize=(8.27, 11.69))
        fig.text(0.08, 0.95, title, fontsize=14, fontweight="bold", va="top")
        y = 0.89
        for heading, body in sections:
            fig.text(0.08, y, heading, fontsize=12, fontweight="bold", va="top")
            lines = textwrap.wrap(body, 82)
            fig.text(0.08, y - 0.03, "\n".join(lines), fontsize=10, va="top", linespacing=1.6)
            y -= 0.07 + 0.022 * len(lines)
        pdf.savefig(fig)
        plt.close(fig)
