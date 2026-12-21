from pathlib import Path
import pandas as pd

#Locate the project folder
project_folder = Path(__file__).resolve().parent

#Locate the database schema

schema_path= (
    project_folder
    /"data"
    /"output"
    /"reports"
    /"database_schema.csv"
    
)

# Locate the extracted research paper directory
reports_folder = project_folder / "data" / "output" / "reports"

# Find extracted research paper text files only
text_files = sorted(
    path for path in reports_folder.glob("*.txt")
    if path.is_file()
    and not path.name.endswith("_prompt.txt")
)


# Check that required files exist

if not schema_path.exists():
    print("ERROR : Database schema not found")

elif not text_files:
    print("ERROR: Extracted research paper text not found.")

else:
    #Read the dtatabse schema
    schema_df = pd.read_csv(
        schema_path,
        dtype=str,
        keep_default_na=False
    )

    #Select the first extracted paper
    paper_path = text_files[0]

    #Read the extracted papaer text
    paper_text = paper_path.read_text(encoding="utf-8")


    print("EXTRACTION PROMPT GENERATOR")
    print("---------------------------")

    print("Schema columns:", len(schema_df))
    print("Paper:", paper_path.name)
    print("Paper characters:", len(paper_text))

    print("\nFiles loaded successfully!")


    # Build a list of all database columns
    schema_lines = []

    for _, row in schema_df.iterrows():
        schema_lines.append(
            f"Column {row['Column Number']}: "
            f"Category={row['Category']!r}; "
            f"Subcategory={row['Subcategory']!r}; "
            f"Field={row['Field Name']!r}"
        )

    schema_text = "\n".join(schema_lines)

    # Create the extraction prompt
    prompt = f"""
You are a scientific research data extraction assistant.

TASK:
Extract information from the supplied research paper
and map it to the provided Mg & Mg Alloy Database schema.

STRICT RULES:
1. Use ONLY the supplied research paper.
2. Do not use external information or prior knowledge.
3. Preserve exact numerical values, symbols, units,
   chemical formulas, and scientific notation.
4. Do not invent missing information.
5. Do not change the database column order.
6. Identify the original page supporting each extracted value.
7. Distinguish the paper's own experimental results
   from results attributed to other studies.
8. Flag ambiguous or conflicting information for human review.
9. Treat the original PDF as the final source of truth.
10. Do not assume an empty schema field means the
    corresponding database column should be deleted.

DATABASE SCHEMA:
{schema_text}

RESEARCH PAPER TEXT:
{paper_text}

OUTPUT INSTRUCTIONS:
Return structured extraction results.

For each extracted value, include:
- Column number
- Extracted value
- Source page
- Supporting evidence
- Verification status

Do not fabricate values for fields that are not reported.
Do not merge results from different experimental conditions.
"""

    # Save the generated prompt
    prompt_folder = project_folder / "data" / "output" / "prompts"
    prompt_folder.mkdir(parents=True, exist_ok=True)

    prompt_path = (
        prompt_folder / f"{paper_path.stem}_prompt.txt"
    )

    prompt_path.write_text(prompt, encoding="utf-8")

    print("\nEXTRACTION PROMPT CREATED")
    print("-------------------------")
    print("Prompt saved to:", prompt_path)
    print("Prompt characters:", len(prompt))

