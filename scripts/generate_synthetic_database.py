
import csv
from pathlib import Path


PROJECT_FOLDER = Path(__file__).resolve().parent.parent
EXAMPLES_FOLDER = PROJECT_FOLDER / "examples"

OUTPUT_FILE = (
    EXAMPLES_FOLDER / "Synthetic_Materials_Database.csv"
)

TOTAL_COLUMNS = 224


def generate_database():
    fields = [
        ("Identification", "Sample", "Sample ID"),
        ("Identification", "Material", "Material"),
        ("Composition", "Chemical composition", "Mg (wt%)"),
        ("Composition", "Chemical composition", "Al (wt%)"),
        ("Composition", "Chemical composition", "Zn (wt%)"),
        ("Processing", "Temperature", "Processing temperature (°C)"),
        ("Processing", "Duration", "Processing duration (min)"),
        ("Mechanical Properties", "Tensile", "Yield strength (MPa)"),
        ("Mechanical Properties", "Tensile", "Ultimate tensile strength (MPa)"),
        ("Mechanical Properties", "Tensile", "Elongation (%)"),
        ("Mechanical Properties", "Hardness", "Vickers hardness (HV)"),
        ("Microstructure", "Grain size", "Average grain size (µm)")
    ]

    while len(fields) < TOTAL_COLUMNS:
        column_number = len(fields) + 1

        fields.append(
            (
                "Synthetic Reserved",
                "Demonstration Placeholder",
                f"Reserved Field {column_number:03d}"
            )
        )

    disclaimer = [
        "SYNTHETIC DATA ONLY - NOT EXPERIMENTAL RESULTS"
    ] + [""] * (TOTAL_COLUMNS - 1)

    title = [
        "Synthetic Magnesium Alloy Demonstration Database"
    ] + [""] * (TOTAL_COLUMNS - 1)

    categories = [field[0] for field in fields]
    subcategories = [field[1] for field in fields]
    field_names = [field[2] for field in fields]

    sample_a = [
        "A", "Mg-Al-Zn", "96", "3", "1",
        "300", "30", "145", "220",
        "8.5", "62", "18"
    ]

    sample_b = [
        "B", "Mg-Al-Zn", "96", "3", "1",
        "350", "30", "160", "245",
        "11.2", "68", "12"
    ]

    sample_a.extend([""] * (TOTAL_COLUMNS - len(sample_a)))
    sample_b.extend([""] * (TOTAL_COLUMNS - len(sample_b)))

    rows = [
        disclaimer,
        title,
        categories,
        subcategories,
        field_names,
        sample_a,
        sample_b
    ]

    if not all(len(row) == TOTAL_COLUMNS for row in rows):
        raise ValueError("Incorrect database column count.")

    EXAMPLES_FOLDER.mkdir(parents=True, exist_ok=True)

    with OUTPUT_FILE.open(
        "x",
        encoding="utf-8-sig",
        newline=""
    ) as file:
        writer = csv.writer(file)
        writer.writerows(rows)

    print("Synthetic database created successfully!")
    print(f"Output file: {OUTPUT_FILE}")
    print(f"Total columns: {TOTAL_COLUMNS}")
    print(f"Total rows: {len(rows)}")
    print("Header rows: 5")
    print("Sample rows: 2")
    print("Scientific fields: 12")
    print("Reserved fields: 212")
    print("Data source: Entirely fictional")


if __name__ == "__main__":
    generate_database()
