
import os
from pathlib import Path

import httpx
from dotenv import load_dotenv

# Locate the project folder
project_folder = Path(__file__).resolve().parent

# Load the API key securely
load_dotenv(project_folder / ".env")

api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    print("ERROR: API key not found.")
    raise SystemExit(1)

print("GEMINI DIRECT API TEST")
print("----------------------")
print("API key loaded successfully!")

# Gemini API endpoint
url = "https://generativelanguage.googleapis.com/v1beta/models"

headers = {
    "x-goog-api-key": api_key
}

try:
    response = httpx.get(
        url,
        headers=headers,
        timeout=30
    )

    print("HTTP status:", response.status_code)

    if response.status_code == 200:
        print("\nGemini API authentication successful!")

        data = response.json()

        print("\nAVAILABLE MODELS")
        print("----------------")

        for model in data.get("models", []):
            name = model.get("name", "Unknown model")
            methods = model.get("supportedGenerationMethods", [])

            print("Model:", name)
            print("Supported methods:", methods)
            print("Supports text generation:", "generateContent" in methods)
            print("-" * 50)

    else:
        print("\nAPI request failed.")

        error = response.json().get("error", {})

        print("Error code:", error.get("code"))
        print("Error status:", error.get("status"))

        raise SystemExit(1)

except httpx.RequestError as error:
    print("\nNetwork request failed.")
    print("Error type:", type(error).__name__)
    raise SystemExit(1)
