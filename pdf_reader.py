
from pathlib import Path
import pymupdf

# Locate the project folder
project_folder = Path(__file__).resolve().parent

# Locate the input and output folders
papers_folder = project_folder / "data" / "input" / "papers"
output_folder = project_folder / "data" / "output" / "reports"

# Ensure the output directory exists
output_folder.mkdir(parents=True, exist_ok=True)

# Find PDF files
pdf_files = sorted(papers_folder.glob("*.pdf"))

if not pdf_files:
    print("ERROR: No PDF files found.")

else:
    # Select the first PDF for testing
    pdf_path = pdf_files[0]

    print("RESEARCH PAPER READER")
    print("---------------------")
    print("Paper:", pdf_path.name)

    # Create the output text filename
    output_text_path = output_folder / f"{pdf_path.stem}.txt"

    total_characters =0
    empty_pages = []

    # Open the PDF
    with pymupdf.open(pdf_path) as document:

        print("Total pages:", len(document))

        with open(output_text_path, "w", encoding="utf-8") as output_file:
            for page_number, page in enumerate(document, start=1):

                #Extract text from each page
                extracted_text = page.get_text("text")

                #Track extracted characters
                total_characters += len(extracted_text)

                if not extracted_text.strip():
                    empty_pages.append(page_number)

                # Write page number and content
                output_file.write(
                    f"\n{'=' * 50} Page {page_number} {'=' * 50}\n"
                )
                output_file.write(extracted_text)
                output_file.write("\n")

                print(f"Page {page_number} processed.")

        if empty_pages:
            print("WARNING: No selectable text found on pages:", ", ".join(map(str, empty_pages)))

    
        print("\nEXTRACTION SUMMARY")
        print("-------------------------")
        print("Total characters:", total_characters)
        print("Pages without extracted text:", empty_pages)
        print("Output file:", output_text_path)

    print("\nFull paper extraction completed!")
