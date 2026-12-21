
import os
import time
from pathlib import Path

import httpx
from dotenv import load_dotenv


# Locate the project folder
project_folder = Path(__file__).resolve().parent

# Load the API key
load_dotenv(project_folder / ".env")

api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    print("ERROR: API key not found.")
    raise SystemExit(1)


# Define Gemini models in order of priority
models = [
    "gemini-3.5-flash",
    "gemini-3.8-flash"
]


# Retry configuration
max_attempts = 4
retry_delay = 5
request_timeout = 120


# HTTP status codes that may represent temporary failures
retryable_status_codes = {
    429,
    500,
    502,
    503,
    504
}


# HTTP errors that should stop execution
permanent_status_codes = {
    400,
    401,
    403
}


# HTTP errors that may indicate an unavailable model
model_unavailable_status_codes = {
    404
}


# Construct an API endpoint for any selected model
def build_api_url(model_name):
    return (
        "https://generativelanguage.googleapis.com"
        f"/v1beta/models/{model_name}:generateContent"
    )


# Safely retrieve API error details
def get_error_details(response):

    try:
        data = response.json()
    except ValueError:
        return {}

    if not isinstance(data, dict):
        return {}

    error = data.get("error", {})

    if not isinstance(error, dict):
        return {}

    return error


# Classify API responses
def classify_response(response):

    status_code = response.status_code

    # Successful request
    if status_code == 200:
        return "success"

    # Retrieve API error details
    error = get_error_details(response)

    error_message = str(
        error.get("message", "")
    ).lower()

    # Permanent request or authentication errors
    if status_code in permanent_status_codes:
        return "stop"

    # Check whether the requested model is unavailable
    if status_code in model_unavailable_status_codes:

        if "model" in error_message and any(
            phrase in error_message
            for phrase in [
                "not found",
                "not available",
                "no longer available",
                "not supported"
            ]
        ):
            return "switch_model"

        return "stop"

    # Check for exhausted quota
    if status_code == 429:

        if any(
            phrase in error_message
            for phrase in [
                "daily quota",
                "daily limit",
                "per day",
                "perday",
                "billing"
            ]
        ):
            return "stop"

        return "retry"

    # Temporary API errors
    if status_code in retryable_status_codes:
        return "retry"

    # Stop on unknown errors
    return "stop"


# Authenticate securely
headers = {
    "x-goog-api-key": api_key,
    "Content-Type": "application/json"
}


# Create a simple test prompt
payload = {
    "contents": [
        {
            "parts": [
                {
                    "text": (
                        "Respond with exactly: "
                        "Research Paper AI Agent is connected."
                    )
                }
            ]
        }
    ]
}


print("GEMINI TEXT GENERATION TEST")
print("---------------------------")
print("Available models:", models)
print("Sending test prompt...")


response = None

try:

    # Iterate through models in priority order
    for model_index, model_name in enumerate(models):

        url = build_api_url(model_name)

        response = None
        decision = None

        print(f"\nTrying model: {model_name}")

        # Retry temporary API and network errors
        for attempt in range(1, max_attempts + 1):

            print(f"\nAttempt {attempt} of {max_attempts}")

            try:

                response = httpx.post(
                    url,
                    headers=headers,
                    json=payload,
                    timeout=request_timeout
                )

                print("HTTP status:", response.status_code)

                # Determine how to handle the response
                decision = classify_response(response)

                print("Response classification:", decision)

                # Successful request
                if decision == "success":
                    break

                # Permanent error
                if decision == "stop":
                    print("Non-retryable API error detected.")
                    break

                # Model-specific error
                if decision == "switch_model":
                    print("Requested model is unavailable.")
                    break

                # Temporary error
                if decision == "retry":
                    print("Temporary Gemini API error.")
                    print(
                        "Retryable status code:",
                        response.status_code
                    )

            except (
                httpx.TimeoutException,
                httpx.ConnectError
            ) as error:

                response = None
                decision = "retry"

                print("Temporary network error.")
                print("Error type:", type(error).__name__)

            # Wait before the next attempt
            if attempt < max_attempts:

                wait_time = retry_delay * (2 ** (attempt - 1))

                print(f"Retrying in {wait_time} seconds...")

                time.sleep(wait_time)

            else:
                print("Maximum retry attempts reached.")

        # Stop switching on success or permanent errors
        if decision in {"success", "stop"}:
            break

        # Move to the next model
        print(f"\nModel failed: {model_name}")

        if model_index + 1 < len(models):
            print("Moving to the next model...")

        else:
            print("No remaining models to try.")

    # Check whether an HTTP response was received
    if response is None:

        print("\nERROR: No final HTTP response received.")
        print("All configured models failed.")

        raise SystemExit(1)

    # Process the final response
    if response.status_code == 200:

        # Safely parse the JSON response
        try:
            data = response.json()

        except ValueError:
            print("ERROR: Invalid JSON response.")
            raise SystemExit(1)

                # Validate the top-level response structure
        if not isinstance(data, dict):
            print("ERROR: Unexpected response structure.")
            raise SystemExit(1)

        candidates = data.get("candidates", [])

        # Validate the candidates data type
        if not isinstance(candidates, list):
            print("ERROR: Invalid candidates structure.")
            raise SystemExit(1)

        if not candidates:
            print("ERROR: No response generated.")
            raise SystemExit(1)

        # Validate the first candidate
        candidate = candidates[0]

        if not isinstance(candidate, dict):
            print("ERROR: Invalid candidate structure.")
            raise SystemExit(1)

        # Validate the content structure
        content = candidate.get("content", {})

        if not isinstance(content, dict):
            print("ERROR: Invalid content structure.")
            raise SystemExit(1)

        # Validate the response parts
        parts = content.get("parts", [])

        if not isinstance(parts, list):
            print("ERROR: Invalid parts structure.")
            raise SystemExit(1)

        # Collect valid generated text
        text_parts = []

        for part in parts:

            if not isinstance(part, dict):
                print("ERROR: Invalid response part.")
                raise SystemExit(1)

            # Ignore internal thinking content
            if part.get("thought", False):
                continue

            text = part.get("text", "")

            if not isinstance(text, str):
                print("ERROR: Invalid text data type.")
                raise SystemExit(1)

            text_parts.append(text)

        generated_text = "".join(text_parts)

        # Reject empty generated text
        if not generated_text.strip():
            print("ERROR: Empty text response.")
            raise SystemExit(1)

        print("\nGEMINI RESPONSE")
        print("---------------")
        print("Successful model:", model_name)
        print(generated_text)

        print("\nText generation successful!")

    else:

        error = get_error_details(response)

        print("\nAPI request failed.")
        print("HTTP status:", response.status_code)
        print("Error code:", error.get("code"))
        print("Error status:", error.get("status"))

        error_message = str(
            error.get("message", "Not provided")
        ).replace(api_key, "[REDACTED]")

        print("Error message:", error_message)

        raise SystemExit(1)


except httpx.RequestError as error:

    print("\nNetwork request failed.")
    print("Error type:", type(error).__name__)

    raise SystemExit(1)
