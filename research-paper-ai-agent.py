
from pathlib import Path
import pandas as pd

# Locate the project and database
project_folder = Path(__file__).resolve().parent

database_path = (
    project_folder
    / "data"
    / "input"
    / "database"
    / "Synthetic_Materials_Database.csv"
)

# Read all rows exactly as data
df = pd.read_csv(
    database_path,
    header=None,
    dtype=str,
    keep_default_na=False
)

# Locate the output folder
report_folder = project_folder / "data" / "output" / "reports"
report_folder.mkdir(parents=True, exist_ok=True)

schema = []

# Inspect all 224 columns
for col in range(df.shape[1]):

    category = df.iat[2, col]
    subcategory = df.iat[3, col]
    field_name = df.iat[4, col]

    schema.append({
        "Column Number": col + 1,
        "Category": category,
        "Subcategory": subcategory,
        "Field Name": field_name
    })

# Convert the schema to a DataFrame
schema_df = pd.DataFrame(schema)

# Save a separate inspection report
report_path = report_folder / "database_schema.csv"

schema_df.to_csv(
    report_path,
    index=False,
    encoding="utf-8-sig"
)

print("DATABASE SCHEMA INSPECTION")
print("--------------------------")
print("Total columns:", len(schema_df))
print("Named fields:", (schema_df["Field Name"] != "").sum())
print("Unnamed fields:", (schema_df["Field Name"] == "").sum())

print("\nSchema report saved to:")
print(report_path)

print("\nInspection completed successfully!")
