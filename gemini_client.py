import os
import re
import time
from pathlib import Path
import math

import httpx
from dotenv import load_dotenv


# Locate the project folder
PROJECT_FOLDER = Path(__file__).resolve().parent


# Gemini API configuration
BASE_API_URL = (
    "https://generativelanguage.googleapis.com"
    "/v1beta/models"
)


# Gemini models in order of priority
DEFAULT_MODELS = (
    "gemini-3.5-flash",
    "gemini-3.8-flash"
)


# Retry configuration
MAX_ATTEMPTS = 4
RETRY_DELAY = 5
REQUEST_TIMEOUT = 120


# HTTP status codes representing temporary failures
RETRYABLE_STATUS_CODES = {
    429,
    500,
    502,
    503,
    504
}


# HTTP errors that should stop execution
PERMANENT_STATUS_CODES = {
    400,
    401,
    403
}
# HTTP errors indicating an unavailable model
MODEL_UNAVAILABLE_STATUS_CODES = {404}


# Base exception for all Gemini client errors
class GeminiClientError(Exception):
    """Base exception for Gemini client errors."""
    pass


# Configuration-related errors
class GeminiConfigurationError(GeminiClientError):
    """Raised when the client configuration is invalid."""
    pass


# API request and network errors
class GeminiRequestError(GeminiClientError):
    """Raised when an API request cannot be completed."""
    pass


# Invalid API response errors
class GeminiResponseError(GeminiClientError):
    """Raised when an API response is invalid or incomplete."""
    pass


# All configured models have failed
class GeminiModelsExhaustedError(GeminiClientError):
    """Raised when all configured models fail."""
    pass

# Securely load the Gemini API key
def load_api_key():
    """Load and validate the Gemini API key."""

    load_dotenv(
        PROJECT_FOLDER / ".env",
        override=False
    )

    api_key = os.getenv("GEMINI_API_KEY")

    # Check for missing or empty credentials
    if not api_key or not api_key.strip():
        raise GeminiConfigurationError(
            "GEMINI_API_KEY was not found or is empty."
        )

    return api_key.strip()


def validate_configuration(
    models=DEFAULT_MODELS,
    max_attempts=MAX_ATTEMPTS,
    retry_delay=RETRY_DELAY,
    request_timeout=REQUEST_TIMEOUT
):
    """Validate configuration before sending API requests."""

    # Validate the model collection
    if not isinstance(models, (list, tuple)) or not models:
        raise GeminiConfigurationError(
            "Models must be a nonempty list or tuple."
        )

    # Validate every configured model
    for model in models:
        build_api_url(model)

    # Validate maximum attempts
    if type(max_attempts) is not int or max_attempts < 1:
        raise GeminiConfigurationError(
            "Maximum attempts must be a positive integer."
        )

    # Validate retry delay
    if (
        type(retry_delay) not in (int, float)
        or not math.isfinite(retry_delay)
        or retry_delay < 0
    ):
        raise GeminiConfigurationError(
            "Retry delay must be a nonnegative finite number."
        )

    # Validate request timeout
    if (
        type(request_timeout) not in (int, float)
        or not math.isfinite(request_timeout)
        or request_timeout <= 0
    ):
        raise GeminiConfigurationError(
            "Request timeout must be a positive finite number."
        )


# Validate dynamic prompt input
def validate_prompt(prompt):
    """Validate a prompt without modifying its content."""

    # Ensure the prompt is a string
    if not isinstance(prompt, str):
        raise GeminiConfigurationError(
            "Prompt must be a string."
        )

    # Reject empty or whitespace-only prompts
    if not prompt.strip():
        raise GeminiConfigurationError(
            "Prompt must not be empty."
        )

    # Preserve the original prompt
    return prompt

# Construct a dynamic Gemini API endpoint
def build_api_url(model_name):
    """Build the generation endpoint for a selected model."""

    # Validate the model name
    if not isinstance(model_name, str):
        raise GeminiConfigurationError(
            "Model name must be a string."
        )

    if not model_name.strip():
        raise GeminiConfigurationError(
            "Model name must not be empty."
        )

    # Reject unsupported characters in model names
    if not re.fullmatch(
        r"[A-Za-z0-9._-]+",
        model_name
    ):
        raise GeminiConfigurationError(
            "Model name contains invalid characters."
        )

    # Construct the API endpoint
    return (
        f"{BASE_API_URL}/"
        f"{model_name}:generateContent"
    )

# Construct authentication headers
def build_headers(api_key):
    """Build HTTP headers for authenticated Gemini requests."""

    # Validate the API key type
    if not isinstance(api_key, str):
        raise GeminiConfigurationError(
            "API key must be a string."
        )

    # Remove surrounding whitespace
    api_key = api_key.strip()

    # Reject empty credentials
    if not api_key:
        raise GeminiConfigurationError(
            "API key must not be empty."
        )

    # Reject whitespace and unsupported header characters
    if any(
        not 33 <= ord(character) <= 126
        for character in api_key
    ):
        raise GeminiConfigurationError(
            "API key contains invalid characters."
        )

    # Construct authentication headers
    return {
        "x-goog-api-key": api_key,
        "Content-Type": "application/json"
    }

# Construct a dynamic Gemini request payload
def build_payload(prompt):
    """Build a Gemini request payload from a valid prompt."""

    # Validate the prompt without modifying its content
    validated_prompt = validate_prompt(prompt)

    # Construct the request payload
    return {
        "contents": [
            {
                "parts": [
                    {
                        "text": validated_prompt
                    }
                ]
            }
        ]
    }


# Generate content using the Gemini API
def generate_content(
    prompt,
    models=DEFAULT_MODELS,
    max_attempts=MAX_ATTEMPTS,
    retry_delay=RETRY_DELAY,
    request_timeout=REQUEST_TIMEOUT
):
    """Send a generation request to the Gemini API."""

    # Validate client configuration
    validate_configuration(
        models=models,
        max_attempts=max_attempts,
        retry_delay=retry_delay,
        request_timeout=request_timeout
    )

    # Construct the request payload
    payload = build_payload(prompt)

    # Select the primary model
    model_name = models[0]

    # Construct the API endpoint
    url = build_api_url(model_name)

    # Load credentials
    api_key = load_api_key()

    # Construct authentication headers
    headers = build_headers(api_key)

    # Send the API request
    try:

        response = httpx.post(
            url,
            headers=headers,
            json=payload,
            timeout=request_timeout
        )

    except httpx.RequestError as error:

        raise GeminiRequestError(
            f"Gemini request failed: "
            f"{type(error).__name__}"
        ) from None

    # Reject unsuccessful HTTP responses
    if response.status_code != 200:

        raise GeminiRequestError(
            f"Gemini returned HTTP status "
            f"{response.status_code}."
        )

    # Return the HTTP response temporarily
    return response
