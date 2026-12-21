
from pathlib import Path
import pandas as pd

# Locate project folders
project_folder = Path(__file__).resolve().parent
output_folder = project_folder / "data" / "output"

schema_path = output_folder / "reports" / "database_schema.csv"
prompts_folder = output_folder / "prompts"
reports_folder = output_folder / "reports"

print("PROMPT VALIDATION")
print("-----------------")

# Find generated prompts
prompt_files = sorted(prompts_folder.glob("*_prompt.txt"))

# Find extracted research paper text files
paper_files = sorted(
    path for path in reports_folder.glob("*.txt")
    if not path.name.endswith("_prompt.txt")
)

# Check required files
if not schema_path.exists():
    print("ERROR: Database schema not found.")
    raise SystemExit(1)

if not prompt_files:
    print("ERROR: No generated prompt found.")
    raise SystemExit(1)

if not paper_files:
    print("ERROR: Original extracted paper not found.")
    raise SystemExit(1)

# Select the first prompt
prompt_path = prompt_files[0]

# Match the extracted paper to its prompt
paper_name = prompt_path.name.removesuffix("_prompt.txt")

matching_papers = [
    path for path in paper_files
    if path.stem == paper_name
]

if not matching_papers:
    print("ERROR: No matching research paper found.")
    print("Expected paper name:", paper_name)
    raise SystemExit(1)

paper_path = matching_papers[0]

# Read both files
prompt_text = prompt_path.read_text(encoding="utf-8")
paper_text = paper_path.read_text(encoding="utf-8")

# Read database schema
schema = pd.read_csv(
    schema_path,
    dtype=str,
    keep_default_na=False
)

# Perform validation checks
checks = {
    "Schema has 224 columns": len(schema) == 224,
    "Contains first column": "Column 1:" in prompt_text,
    "Contains last column": "Column 224:" in prompt_text,
    "Contains research paper": "RESEARCH PAPER TEXT:" in prompt_text,
    "Contains extraction rules": "STRICT RULES:" in prompt_text,
    "Contains output instructions": "OUTPUT INSTRUCTIONS:" in prompt_text,
    "Complete paper text included": paper_text in prompt_text,
}

print("\nPrompt:", prompt_path.name)
print("Paper:", paper_path.name)

print("\nVALIDATION RESULTS")
print("-----------------")

for check, passed in checks.items():
    status = "PASS" if passed else "FAIL"
    print(f"{status}: {check}")

print("\nPrompt characters:", len(prompt_text))
print("Paper characters:", len(paper_text))

if all(checks.values()):
    print("\nAll 7 validation checks PASSED!")
else:
    print("\nPrompt validation FAILED!")
    raise SystemExit(1)
