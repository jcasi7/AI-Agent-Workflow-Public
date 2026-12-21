
from pathlib import Path

import pymupdf


PROJECT_FOLDER = Path(__file__).resolve().parent.parent
EXAMPLES_FOLDER = PROJECT_FOLDER / "examples"

OUTPUT_FILE = (
    EXAMPLES_FOLDER / "Synthetic_Magnesium_Alloy_Study.pdf"
)

TITLE = (
    "Influence of Processing Temperature on the "
    "Mechanical Properties of Magnesium Alloys"
)

DISCLAIMER = (
    "SYNTHETIC DEMONSTRATION ONLY - "
    "NOT EXPERIMENTAL RESEARCH"
)


def add_page(document, heading, content):
    page = document.new_page(width=595, height=842)

    page.insert_text(
        (45, 35),
        DISCLAIMER,
        fontsize=9,
        color=(0.65, 0.1, 0.1)
    )

    page.draw_line(
        (45, 48),
        (550, 48),
        color=(0.12, 0.22, 0.38),
        width=1
    )

    heading_space = page.insert_textbox(
        pymupdf.Rect(45, 65, 550, 145),
        heading,
        fontsize=18,
        fontname="hebo",
        color=(0.12, 0.22, 0.38)
    )

    if heading_space < 0:
        raise ValueError("Page heading does not fit.")

    remaining_space = page.insert_textbox(
    pymupdf.Rect(45, 155, 550, 775),
    content,
    fontsize=10.5,
    fontname="helv",
    lineheight=1.2
    )

    if remaining_space < 0:
        raise ValueError("Page content does not fit.")

    page.draw_line(
        (45, 790),
        (550, 790),
        color=(0.12, 0.22, 0.38),
        width=0.5
    )

    page.insert_text(
        (45, 810),
        f"Synthetic research demonstration | Page {page.number + 1}",
        fontsize=9
    )


def generate_paper():
    EXAMPLES_FOLDER.mkdir(parents=True, exist_ok=True)

    if OUTPUT_FILE.exists():
        raise FileExistsError(
            "Synthetic PDF already exists. "
            "Existing file will not be overwritten."
        )

    page_one = """
Budly Casimir
AI Agent Workflow - Software Demonstration

ABSTRACT

This fictional study demonstrates the extraction of materials
science information from research documents into a structured
database. Two synthetic magnesium alloy samples, designated
Sample A and Sample B, are described using predefined
composition, processing, mechanical and microstructural values.

The document is intended exclusively for software testing.
No physical experiments were performed, and all numerical
values are fictional.

1. INTRODUCTION

Research papers frequently contain scientific information
distributed across multiple sections. Extracting this information
into structured databases requires careful preservation of
numerical values, measurement units and scientific notation.

This demonstration provides a controlled document with known
reference values for testing a research-paper extraction workflow.

2. MATERIALS AND COMPOSITION

Both Sample A and Sample B represent a fictional Mg-Al-Zn alloy.

Sample A:
Mg: 96 wt%
Al: 3 wt%
Zn: 1 wt%

Sample B:
Mg: 96 wt%
Al: 3 wt%
Zn: 1 wt%
""".strip()

    page_two = """
3. SYNTHETIC METHODOLOGY

The following processing conditions are predefined fictional
parameters. They do not represent laboratory procedures that
were actually performed.

Sample A:
Processing temperature: 300 \u00B0C
Processing duration: 30 min

Sample B:
Processing temperature: 350 \u00B0C
Processing duration: 30 min

4. SYNTHETIC MECHANICAL PROPERTIES

Sample A:
Yield strength: 145 MPa
Ultimate tensile strength: 220 MPa
Elongation: 8.5%
Vickers hardness: 62 HV

Sample B:
Yield strength: 160 MPa
Ultimate tensile strength: 245 MPa
Elongation: 11.2%
Vickers hardness: 68 HV

5. SYNTHETIC MICROSTRUCTURAL PROPERTIES

Sample A:
Average grain size: 18 \u00B5m

Sample B:
Average grain size: 12 \u00B5m

All values in this section are fictional reference data
created specifically for software verification.
""".strip()

    page_three = """
6. DISCUSSION

Within this fictional dataset, Sample B has higher assigned
yield strength, ultimate tensile strength, elongation and
Vickers hardness than Sample A.

Sample B also has a smaller assigned average grain size.

These differences were intentionally introduced to provide
distinct reference values for testing sample identification,
numerical extraction and structured data mapping.

The assigned values must not be interpreted as evidence of
a physical relationship between processing temperature and
magnesium alloy properties.

7. CONCLUSION

This synthetic document provides two distinguishable sample
records containing composition, processing, mechanical and
microstructural information.

The document supports testing of PDF text extraction,
schema-aware prompt generation, scientific symbol preservation
and structural prompt validation.

Future software tests may compare extracted results against
the corresponding synthetic materials database.

8. DATA AVAILABILITY

The corresponding fictional reference dataset is provided in:

Synthetic_Materials_Database.csv

9. RESEARCH INTEGRITY STATEMENT

No experiments were conducted.
No external research papers were used.
No confidential research data was included.
No scientific conclusions are asserted.

This document is a software testing fixture, not a scientific
publication.
""".strip()

    with pymupdf.open() as document:
        add_page(document, TITLE, page_one)
        add_page(document, "Methodology and Results", page_two)
        add_page(document, "Discussion and Conclusion", page_three)

        document.set_metadata({
            "title": TITLE,
            "author": "Budly Casimir",
            "subject": "Synthetic software demonstration",
            "keywords": "synthetic, testing, magnesium, AI agent"
        })

        document.save(str(OUTPUT_FILE))

    print("Synthetic research PDF created successfully!")
    print(f"Output file: {OUTPUT_FILE}")
    print("Total pages: 3")
    print("Data source: Entirely fictional")


if __name__ == "__main__":
    generate_paper()
