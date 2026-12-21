# Research Paper Extraction AI Agent

![Python](https://img.shields.io/badge/Python-3.14.2-blue)
![Status](https://img.shields.io/badge/Status-In%20Development-orange)
![Tests](https://img.shields.io/badge/Tests-51%20Passing-brightgreen)
![Data](https://img.shields.io/badge/Demonstration-Synthetic%20Data-lightgrey)

A Python-based research automation project designed to transform scientific research papers into structured, verifiable data through AI-assisted extraction, schema-aware processing, and systematic validation.

## Project Overview

Scientific research papers contain valuable information distributed across text, tables, figures, and experimental results. Manually extracting this information into structured databases can be time-consuming and susceptible to transcription errors, inconsistent formatting, and missing information.

This project aims to automate that process while preserving the accuracy, terminology, scientific notation, and units reported in the original research materials.

The current implementation provides a reproducible document-processing and prompt-generation pipeline, supported by Gemini API diagnostics, modular Python components, and automated software testing.

The public demonstration uses entirely synthetic research materials.

## Key Features

### Implemented

- Database schema extraction from structured CSV files.
- Support for a synthetic 224-column materials database.
- PDF text extraction with page-level identification.
- Schema-aware AI extraction prompt generation.
- Preservation of scientific symbols, units, and terminology within generated prompts.
- Automated prompt completeness validation.
- Gemini REST API connectivity and model discovery diagnostics.
- Exponential backoff and automatic model fallback in the standalone generation diagnostic.
- Secure environment variable configuration.
- Synthetic research database and PDF generation.
- Automated unit testing and reproducibility verification.

### In Development

- Reusable Gemini client integration.
- Integrated retry and model fallback mechanisms.
- Structured AI response validation.
- Automated research data extraction.
- Independent extraction comparison.
- Scientific evidence verification.
- Automated Excel and CSV population.
- End-to-end workflow orchestration.

## System Architecture

The architecture separates document processing, AI integration, validation, and future data export responsibilities.

```mermaid
flowchart TD
    A[Synthetic Research PDF] --> C[PDF Text Extraction]
    B[Synthetic Materials Database] --> D[Database Schema Extraction]
    C --> E[Extraction Prompt Generation]
    D --> E
    E --> F[Prompt Validation]
    F -.-> G[Reusable Gemini Client Integration]
    G -.-> H[AI-Assisted Data Extraction]
    H -.-> I[Independent Extraction Comparison]
    I -.-> J[Scientific Evidence Verification]
    J -.-> K{Critical Fields Verified?}
    K -. No .-> L[Human Review]
    L -.-> J
    K -. Yes .-> M[Excel and CSV Generation]
    M -.-> N[Final Quality Assurance]
    classDef implemented fill:#dcfce7,stroke:#16a34a,color:#14532d
    classDef development fill:#fef3c7,stroke:#d97706,color:#78350f
    classDef planned fill:#f1f5f9,stroke:#94a3b8,color:#334155
    class A,B,C,D,E,F implemented
    class G development
    class H,I,J,K,L,M,N planned
```

**Architecture status:**

- Green: Implemented and locally verified.
- Amber: Integration in development.
- Gray: Planned functionality.

The currently implemented local workflow ends at prompt validation. Subsequent stages represent the intended architecture.

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Core application development |
| Pandas | Structured data and database schema processing |
| OpenPyXL | Excel processing support |
| PyMuPDF | PDF document and text extraction |
| HTTPX | HTTP requests and Gemini REST API communication |
| Python-dotenv | Secure environment variable loading |
| Gemini API | AI integration and generation diagnostics |
| Unittest | Automated software testing |
| Git | Version control |
| VS Code | Development environment |
| PowerShell | Local development and execution |

## Getting Started

### Prerequisites

The project has been developed and tested using:

- Python 3.14.2
- Windows PowerShell
- Git
- Visual Studio Code (optional)

An internet connection is required to install dependencies. A Gemini API key is only required for optional live API diagnostics.

### 1. Obtain the Project

Download or clone the repository from GitHub and open the project directory in a terminal.

Run all commands from the project root directory.

### 2. Create a Virtual Environment

```powershell
python -m venv .venv
```

Activate the virtual environment:

```powershell
.\.venv\Scripts\Activate.ps1
```

Verify the Python version:

```powershell
python --version
```

The verified development environment uses Python 3.14.2.

### 3. Install Dependencies

```powershell
python -m pip install -r requirements.txt
```

Verify dependency compatibility:

```powershell
python -m pip check
```

Expected result:

```text
No broken requirements found.
```

### 4. Verify Installation

```powershell
python -c "import pandas, openpyxl, pymupdf, httpx, dotenv; print('All required libraries imported successfully.')"
```

The local demonstration can now be executed without configuring an API key.

If virtual environment activation is unavailable, commands can also be executed using the environment's Python interpreter directly:

```powershell
.\.venv\Scripts\python.exe -m pip check
```

The documented setup has been verified on Windows PowerShell. Other operating systems may require different environment activation commands.

## Run the Demonstration

The public demonstration uses fictional research materials to reproduce the currently implemented local processing workflow.

No private research data, Gemini API key, or live AI request is required.

### 1. Prepare Demonstration Inputs

Create the required runtime directories:

```powershell
New-Item -ItemType Directory -Force -Path `
    ".\data\input\database", `
    ".\data\input\papers", `
    ".\data\output\reports", `
    ".\data\output\prompts", `
    ".\data\output\corrected", `
    ".\data\output\csv" | Out-Null
```

Copy the synthetic demonstration files:

```powershell
Copy-Item `
    ".\examples\Synthetic_Materials_Database.csv" `
    ".\data\input\database\Synthetic_Materials_Database.csv"

Copy-Item `
    ".\examples\Synthetic_Magnesium_Alloy_Study.pdf" `
    ".\data\input\papers\Synthetic_Magnesium_Alloy_Study.pdf"
```

Use a clean demonstration workspace containing only the intended input files. Copying the demonstration files may overwrite existing files with the same names.

### 2. Generate the Database Schema

```powershell
python research-paper-ai-agent.py
```

This script reads the synthetic materials database and generates a structured representation of its 224-column schema.

Generated output:

```text
data/output/reports/database_schema.csv
```

### 3. Extract Research Paper Text

```powershell
python pdf_reader.py
```

This script extracts text from the synthetic three-page research PDF and preserves page-level identification.

Generated output:

```text
data/output/reports/Synthetic_Magnesium_Alloy_Study.txt
```

### 4. Generate the Extraction Prompt

```powershell
python prompt_generator.py
```

This script combines the database schema, extracted research text, and strict extraction instructions into a structured AI prompt.

Generated output:

```text
data/output/prompts/Synthetic_Magnesium_Alloy_Study_prompt.txt
```

### 5. Validate the Extraction Prompt

```powershell
python prompt_validator.py
```

The validator performs seven checks covering schema size, required prompt sections, boundary column references, and inclusion of the complete extracted research text.

Expected result: all seven validation checks pass.

### Complete Local Workflow

Once the demonstration inputs have been prepared, execute the following commands individually and in order:

```powershell
python research-paper-ai-agent.py
python pdf_reader.py
python prompt_generator.py
python prompt_validator.py
```

Confirm that each script produces its expected output before proceeding to the next command. Stop and investigate any reported errors or missing files.

### Generated Outputs

| Output | Description |
|---|---|
| `database_schema.csv` | Structured representation of 224 database columns |
| `Synthetic_Magnesium_Alloy_Study.txt` | Extracted research text with page markers |
| `Synthetic_Magnesium_Alloy_Study_prompt.txt` | Generated schema-aware extraction prompt |

The generated schema and extracted research text are stored in `data/output/reports/`.

The generated extraction prompt is stored in `data/output/prompts/`.

### Regenerate Synthetic Examples (Optional)

The included generator scripts can recreate the fictional demonstration materials:

```powershell
python scripts/generate_synthetic_database.py
python scripts/generate_synthetic_paper.py
```

Copy the regenerated examples into the runtime input directories before repeating the workflow.

### Current Demonstration Limitations

- Execute the four workflow scripts sequentially.
- The database schema script uses a predefined input filename.
- PDF processing currently selects the first matching PDF in alphabetical order.
- Prompt generation selects the first eligible extracted text file in alphabetical order.
- Prompt validation selects the first matching prompt and checks its corresponding research text.
- Existing generated files may be overwritten during repeated execution.
- Some scripts report missing inputs without returning a nonzero exit code.
- Scanned PDFs requiring OCR are not currently supported.
- Prompt validation does not establish scientific extraction accuracy.
- Automated AI extraction and final spreadsheet population remain in development.

The currently implemented demonstration ends at validated extraction prompt generation.

## Gemini API Integration

The project includes optional standalone diagnostics for Gemini API connectivity, model discovery, and content generation.

These diagnostics are separate from the local synthetic demonstration.

### Configure API Credentials

Obtain a Gemini API key from [Google AI Studio](https://aistudio.google.com/).

Create a local environment configuration file without overwriting an existing configuration:

```powershell
if (-not (Test-Path .env)) {
    Copy-Item .env.example .env
} else {
    Write-Host ".env already exists. No changes made."
}
```

Open `.env` and configure the `GEMINI_API_KEY` variable using your own API key.

Never commit or publicly share the `.env` file.

Verify credential loading without displaying the key:

```powershell
python -c "from gemini_client import load_api_key; load_api_key(); print('API key loaded successfully.')"
```

### API Connectivity and Model Discovery

```powershell
python gemini_api_test.py
```

This diagnostic verifies API connectivity and retrieves available model information.

### Live Content Generation

```powershell
python gemini_generation_test.py
```

The generation diagnostic sends a short connectivity test prompt rather than the research paper or generated extraction prompt.

The standalone diagnostic supports:

- Configurable request timeouts.
- Retry handling for temporary service failures.
- Exponential backoff.
- Automatic model fallback.
- Network error handling.
- Permanent error classification.

The reusable Gemini client currently supports configuration validation, request construction, and basic content generation. Integration of retry, fallback, and structured response validation remains in development.

Live API execution depends on network connectivity, valid credentials, model availability, service capacity, and account quota. API requests may incur charges.

## Testing and Verification

### Automated Test Inventory

| Test group | Tests |
|---|---:|
| Gemini client configuration | 15 |
| Gemini request generation | 19 |
| Standalone retry and model fallback | 17 |
| **Total** | **51** |

The tests use mocked API responses and cover configuration validation, request construction, temporary service failures, network failures, model switching, and exhausted-model handling within the current implementation scope.

### Run the Test Suite

From the project root with the virtual environment activated:

```powershell
python -m unittest discover -s . -p "test_*.py" -v
```

Alternatively, use the virtual environment interpreter directly:

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s . -p "test_*.py" -v
```

Run individual test modules:

```powershell
python -m unittest test_gemini_client -v
python -m unittest test_gemini_fallback -v
```

The verified full-suite result was 51 passing tests, zero failures or errors, and exit code 0. The automated suite does not require live API calls or an actual API key. Simulated failure messages may appear during negative test cases.

### Verified Synthetic Demonstration Results

| Metric | Verified result |
|---|---:|
| Database schema columns | 224 |
| PDF pages extracted | 3/3 |
| Extracted source characters | 3,620 |
| Text report characters (including page markers) | 3,953 |
| Local workflow scripts completed | 4/4 |
| Built-in prompt validation checks | 7/7 |
| Detailed prompt completeness checks | 15/15 |
| Matching SHA256 file hashes | 5/5 |
| Automated unit tests passed | 51/51 |
| Python files compiled successfully | 11/11 |
| Live API requests required for local demonstration | 0 |

These results were recorded during local verification on Windows PowerShell using Python 3.14.2.

### Reproducibility and Quality Assurance

The local workflow was repeated using the same synthetic inputs and environment. SHA256 comparisons confirmed that both input files remained unchanged and all three generated outputs were reproduced identically. Separate checks confirmed that prompt validation did not modify the generated files.

The detailed prompt verification checked all 224 column definitions in order, inclusion of the complete extracted research text, and required prompt sections. These checks are separate from the seven built-in validator checks.

### Testing Limitations

The 51 passing tests represent the current automated test suite, not a measurement of code coverage or scientific extraction accuracy. The document-processing pipeline has been checked through local integration verification; dedicated automated regression tests for that pipeline remain future work.

Mocked API tests do not guarantee live service availability. Scientific field-level accuracy, evidence verification, independent extraction comparison, and final Excel and CSV population have not yet been established. Continuous integration is not currently configured.

## Repository Structure

```text
AI-Agent-Workflow-Public/
|
|-- examples/
|   |-- Synthetic_Materials_Database.csv
|   `-- Synthetic_Magnesium_Alloy_Study.pdf
|
|-- scripts/
|   |-- generate_synthetic_database.py
|   `-- generate_synthetic_paper.py
|
|-- data/
|   |-- input/
|   |   |-- database/
|   |   `-- papers/
|   `-- output/
|       |-- corrected/
|       |-- csv/
|       |-- prompts/
|       `-- reports/
|
|-- research-paper-ai-agent.py
|-- pdf_reader.py
|-- prompt_generator.py
|-- prompt_validator.py
|-- gemini_client.py
|-- gemini_api_test.py
|-- gemini_generation_test.py
|-- test_gemini_client.py
|-- test_gemini_fallback.py
|-- requirements.txt
|-- .env.example
|-- .gitignore
`-- README.md
```

Runtime input and output directories are prepared locally when running the demonstration.

## Security and Research Integrity

The public demonstration is designed to operate independently of private research materials.

Security and research integrity principles include:

- Use synthetic research materials for public demonstrations.
- Store API credentials in local environment variables.
- Exclude credentials and virtual environments from version control.
- Avoid publishing confidential research documents.
- Restrict future scientific extraction to supplied source materials.
- Preserve original scientific notation, symbols, and units.
- Avoid inventing missing scientific information.
- Require source evidence for future extracted values.
- Flag unresolved discrepancies for human review.

The synthetic demonstration is intended to verify software functionality, not establish scientific extraction accuracy.

## Development Roadmap

| Milestone | Status |
|---|---|
| Project environment and dependency configuration | Complete |
| Database schema extraction | Complete |
| PDF text extraction | Complete |
| Extraction prompt generation | Complete |
| Prompt validation | Complete |
| Gemini API connectivity diagnostics | Complete |
| Standalone retry and model fallback | Complete |
| Automated unit testing | Complete for current scope |
| Synthetic demonstration integration | Complete |
| Reusable Gemini client integration | In progress |
| Structured AI response validation | Planned |
| Automated research data extraction | Planned |
| Independent extraction comparison | Planned |
| Scientific evidence verification | Planned |
| Automated Excel and CSV export | Planned |
| End-to-end agent orchestration | Planned |

## Author

**Budly Casimir**

Computer Science Student

Project interests: artificial intelligence, software engineering, research automation, structured data processing, and reliable software systems.
