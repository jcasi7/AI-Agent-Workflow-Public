import json
import unittest
from unittest.mock import patch

import httpx

from gemini_client import (
    DEFAULT_MODELS,
    MAX_ATTEMPTS,
    RETRY_DELAY,
    REQUEST_TIMEOUT,
    GeminiClientError,
    GeminiConfigurationError,
    GeminiRequestError,
    GeminiResponseError,
    GeminiModelsExhaustedError,
    load_api_key,
    validate_configuration,
    validate_prompt,
    build_api_url,
    build_headers,
    build_payload,
    generate_content
)


class TestGeminiClientConfiguration(unittest.TestCase):

    # Verify the default model priority
    def test_default_models(self):

        self.assertEqual(
            DEFAULT_MODELS,
            (
                "gemini-3.5-flash",
                "gemini-3.8-flash"
            )
        )

    # Verify the default retry settings
    def test_default_retry_configuration(self):

        self.assertEqual(MAX_ATTEMPTS, 4)
        self.assertEqual(RETRY_DELAY, 5)
        self.assertEqual(REQUEST_TIMEOUT, 120)

    # Verify the exception hierarchy
    def test_exception_inheritance(self):

        exception_classes = [
            GeminiConfigurationError,
            GeminiRequestError,
            GeminiResponseError,
            GeminiModelsExhaustedError
        ]

        for exception_class in exception_classes:

            with self.subTest(exception=exception_class):

                self.assertTrue(
                    issubclass(
                        exception_class,
                        GeminiClientError
                    )
                )

    # Verify that client exceptions can be caught
    def test_exception_handling(self):

        with self.assertRaises(GeminiClientError):

            raise GeminiConfigurationError(
                "Simulated configuration error."
            )

    # Test successful API key loading
    @patch("gemini_client.load_dotenv")
    @patch(
        "gemini_client.os.getenv",
        return_value="test-api-key"
    )
    def test_valid_api_key(
        self,
        mock_getenv,
        mock_load_dotenv
    ):

        self.assertEqual(
            load_api_key(),
            "test-api-key"
        )

        mock_getenv.assert_called_once_with(
            "GEMINI_API_KEY"
        )

        mock_load_dotenv.assert_called_once()

    # Test missing API key
    @patch("gemini_client.load_dotenv")
    @patch(
        "gemini_client.os.getenv",
        return_value=None
    )
    def test_missing_api_key(
        self,
        mock_getenv,
        mock_load_dotenv
    ):

        with self.assertRaises(GeminiConfigurationError):

            load_api_key()

    # Test empty API key
    @patch("gemini_client.load_dotenv")
    @patch(
        "gemini_client.os.getenv",
        return_value=""
    )
    def test_empty_api_key(
        self,
        mock_getenv,
        mock_load_dotenv
    ):

        with self.assertRaises(GeminiConfigurationError):

            load_api_key()

    # Test whitespace-only API key
    @patch("gemini_client.load_dotenv")
    @patch(
        "gemini_client.os.getenv",
        return_value="   "
    )
    def test_whitespace_api_key(
        self,
        mock_getenv,
        mock_load_dotenv
    ):

        with self.assertRaises(GeminiConfigurationError):

            load_api_key()

    # Test API key whitespace removal
    @patch("gemini_client.load_dotenv")
    @patch(
        "gemini_client.os.getenv",
        return_value="  test-api-key  "
    )
    def test_api_key_whitespace_removal(
        self,
        mock_getenv,
        mock_load_dotenv
    ):

        self.assertEqual(
            load_api_key(),
            "test-api-key"
        )

    # Test the default configuration
    def test_valid_default_configuration(self):

        validate_configuration()

    # Test a valid custom configuration
    def test_valid_custom_configuration(self):

        validate_configuration(
            models=["gemini-3.5-flash"],
            max_attempts=2,
            retry_delay=0,
            request_timeout=60
        )

    # Test invalid model configurations
    def test_invalid_models(self):

        invalid_models = [
            [],
            (),
            "gemini",
            None,
            [""],
            ["   "],
            [123]
        ]

        for models in invalid_models:

            with self.subTest(models=models):

                with self.assertRaises(
                    GeminiConfigurationError
                ):

                    validate_configuration(
                        models=models
                    )

    # Test invalid retry attempt configurations
    def test_invalid_max_attempts(self):

        invalid_attempts = [
            0,
            -1,
            True,
            False,
            2.5,
            "4",
            None
        ]

        for attempts in invalid_attempts:

            with self.subTest(attempts=attempts):

                with self.assertRaises(
                    GeminiConfigurationError
                ):

                    validate_configuration(
                        max_attempts=attempts
                    )

    # Test invalid retry delay configurations
    def test_invalid_retry_delay(self):

        invalid_delays = [
            -5,
            float("inf"),
            float("-inf"),
            float("nan"),
            True,
            "5",
            None
        ]

        for delay in invalid_delays:

            with self.subTest(delay=delay):

                with self.assertRaises(
                    GeminiConfigurationError
                ):

                    validate_configuration(
                        retry_delay=delay
                    )

    # Test invalid request timeout configurations
    def test_invalid_request_timeout(self):

        invalid_timeouts = [
            0,
            -10,
            float("inf"),
            float("-inf"),
            float("nan"),
            True,
            "120",
            None
        ]

        for timeout in invalid_timeouts:

            with self.subTest(timeout=timeout):

                with self.assertRaises(
                    GeminiConfigurationError
                ):

                    validate_configuration(
                        request_timeout=timeout
                    )

class TestGeminiClientGeneration(unittest.TestCase):

    # Test valid prompt input
    def test_valid_prompt(self):

        prompt = "Extract alloy composition."

        self.assertEqual(
            validate_prompt(prompt),
            prompt
        )

    # Test invalid prompt input
    def test_invalid_prompts(self):

        invalid_prompts = [
            None,
            "",
            "   ",
            "\n\t",
            123,
            True,
            [],
            {}
        ]

        for prompt in invalid_prompts:

            with self.subTest(prompt=prompt):

                with self.assertRaises(
                    GeminiConfigurationError
                ):
                    validate_prompt(prompt)

    # Test scientific content preservation
    def test_prompt_content_preservation(self):

        prompt = (
            "  Temperature: 350 \u00b0C\n"
            "Grain size: 25 \u03bcm\n"
            "Composition: 5 wt%\n"
            "Phase: \u03b1-Mg\n  "
        )

        self.assertEqual(
            validate_prompt(prompt),
            prompt
        )

    # Test endpoints for all configured models
    def test_valid_api_endpoints(self):

        for model in DEFAULT_MODELS:

            with self.subTest(model=model):

                expected_url = (
                    "https://generativelanguage.googleapis.com"
                    f"/v1beta/models/{model}:generateContent"
                )

                self.assertEqual(
                    build_api_url(model),
                    expected_url
                )

    # Test invalid model names
    def test_invalid_model_names(self):

        invalid_models = [
            None,
            "",
            "   ",
            123,
            True,
            [],
            "gemini model",
            "gemini/model",
            "gemini?model",
            "gemini#model",
            "gemini:model",
            "https://example.com"
        ]

        for model in invalid_models:

            with self.subTest(model=model):

                with self.assertRaises(
                    GeminiConfigurationError
                ):
                    build_api_url(model)

    # Test authentication header construction
    def test_valid_headers(self):

        self.assertEqual(
            build_headers("test-api-key"),
            {
                "x-goog-api-key": "test-api-key",
                "Content-Type": "application/json"
            }
        )

    # Test credential whitespace removal
    def test_header_whitespace_removal(self):

        headers = build_headers("  test-api-key  ")

        self.assertEqual(
            headers["x-goog-api-key"],
            "test-api-key"
        )

    # Test invalid authentication credentials
    def test_invalid_header_keys(self):

        invalid_keys = [
            None,
            "",
            "   ",
            123,
            True,
            [],
            {},
            "test api key",
            "test\napi-key",
            "test\rapi-key",
            "test\tapi-key",
            "test-\u00e9-key",
            "test\x00key"
        ]

        for index, api_key in enumerate(invalid_keys):

            with self.subTest(case=index):

                with self.assertRaises(
                    GeminiConfigurationError
                ):
                    build_headers(api_key)

    # Test credential loader and header integration
    @patch("gemini_client.load_dotenv")
    @patch(
        "gemini_client.os.getenv",
        return_value="test-api-key"
    )
    def test_credential_header_integration(
        self,
        mock_getenv,
        mock_load_dotenv
    ):

        headers = build_headers(load_api_key())

        self.assertEqual(
            headers["x-goog-api-key"],
            "test-api-key"
        )

    # Test basic payload construction
    def test_valid_payload(self):

        prompt = "Extract research data."

        self.assertEqual(
            build_payload(prompt),
            {
                "contents": [
                    {
                        "parts": [
                            {"text": prompt}
                        ]
                    }
                ]
            }
        )

    # Test different dynamic prompts
    def test_dynamic_payloads(self):

        prompts = [
            "Extract alloy composition.",
            "Extract mechanical properties.",
            "Extract manufacturing parameters.",
            "Verify extracted information."
        ]

        for prompt in prompts:

            with self.subTest(prompt=prompt):

                payload = build_payload(prompt)

                self.assertEqual(
                    payload["contents"][0]["parts"][0]["text"],
                    prompt
                )

    # Test invalid payload inputs
    def test_invalid_payloads(self):

        invalid_prompts = [
            None,
            "",
            "   ",
            "\n\t",
            123,
            True,
            [],
            {}
        ]

        for prompt in invalid_prompts:

            with self.subTest(prompt=prompt):

                with self.assertRaises(
                    GeminiConfigurationError
                ):
                    build_payload(prompt)

    # Test JSON serialization and scientific symbols
    def test_payload_json_round_trip(self):

        prompt = (
            "  Temperature: 350 \u00b0C\n"
            "Grain size: 25 \u03bcm\n"
            "Phase: \u03b1-Mg\n"
            "Density: 1.74 g/cm\u00b3\n  "
        )

        payload = build_payload(prompt)

        restored_payload = json.loads(
            json.dumps(
                payload,
                ensure_ascii=False
            )
        )

        self.assertEqual(restored_payload, payload)

        self.assertEqual(
            restored_payload["contents"][0]["parts"][0]["text"],
            prompt
        )

    # Test large research-paper payloads
    def test_large_payload(self):

        target_length = 275785

        sample_text = (
            "Research data: Mg alloy, "
            "temperature and composition.\n"
        )

        prompt = (
            sample_text * (
                target_length // len(sample_text) + 1
            )
        )[:target_length]

        payload = build_payload(prompt)

        restored_payload = json.loads(
            json.dumps(payload)
        )

        restored_prompt = (
            restored_payload["contents"][0]["parts"][0]["text"]
        )

        self.assertEqual(
            len(restored_prompt),
            target_length
        )

        self.assertEqual(restored_prompt, prompt)

    # Test successful simulated generation
    @patch(
        "gemini_client.load_api_key",
        return_value="test-api-key"
    )
    @patch("gemini_client.httpx.post")
    def test_successful_generation(
        self,
        mock_post,
        mock_key
    ):

        mock_response = httpx.Response(
            200,
            json={
                "candidates": [
                    {
                        "content": {
                            "parts": [
                                {"text": "Simulated response."}
                            ]
                        }
                    }
                ]
            }
        )

        mock_post.return_value = mock_response

        prompt = "Extract alloy composition."

        response = generate_content(prompt)

        self.assertIs(response, mock_response)

        mock_post.assert_called_once_with(
            "https://generativelanguage.googleapis.com"
            "/v1beta/models/gemini-3.5-flash:generateContent",
            headers={
                "x-goog-api-key": "test-api-key",
                "Content-Type": "application/json"
            },
            json={
                "contents": [
                    {
                        "parts": [
                            {"text": prompt}
                        ]
                    }
                ]
            },
            timeout=120
        )

        mock_key.assert_called_once()

    # Test custom model and timeout configuration
    @patch(
        "gemini_client.load_api_key",
        return_value="test-api-key"
    )
    @patch("gemini_client.httpx.post")
    def test_custom_generation_configuration(
        self,
        mock_post,
        mock_key
    ):

        mock_post.return_value = httpx.Response(200)

        generate_content(
            "Test prompt",
            models=["gemini-3.8-flash"],
            max_attempts=2,
            retry_delay=0,
            request_timeout=60
        )

        mock_post.assert_called_once()

        self.assertEqual(
            mock_post.call_args.args[0],
            build_api_url("gemini-3.8-flash")
        )

        self.assertEqual(
            mock_post.call_args.kwargs["timeout"],
            60
        )

    # Test invalid inputs before API communication
    @patch("gemini_client.load_api_key")
    @patch("gemini_client.httpx.post")
    def test_invalid_generation_inputs(
        self,
        mock_post,
        mock_key
    ):

        test_cases = [
            ("", {}),
            (None, {}),
            (123, {}),
            ("Valid prompt", {"models": []}),
            ("Valid prompt", {
                "models": ["gemini/model"]
            }),
            ("Valid prompt", {
                "models": [
                    "gemini-3.5-flash",
                    "invalid/model"
                ]
            }),
            ("Valid prompt", {"request_timeout": 0}),
            ("Valid prompt", {"max_attempts": 0})
        ]

        for index, (prompt, settings) in enumerate(test_cases):

            with self.subTest(case=index):

                with self.assertRaises(
                    GeminiConfigurationError
                ):
                    generate_content(
                        prompt,
                        **settings
                    )

        mock_post.assert_not_called()
        mock_key.assert_not_called()

    # Test simulated network failures
    @patch(
        "gemini_client.load_api_key",
        return_value="test-api-key"
    )
    @patch("gemini_client.httpx.post")
    def test_generation_network_failures(
        self,
        mock_post,
        mock_key
    ):

        network_errors = [
            httpx.ConnectError("Simulated failure"),
            httpx.ReadTimeout("Simulated timeout")
        ]

        for network_error in network_errors:

            with self.subTest(
                error=type(network_error).__name__
            ):

                mock_post.reset_mock()
                mock_post.side_effect = network_error

                with self.assertRaises(GeminiRequestError):

                    generate_content("Test prompt")

                mock_post.assert_called_once()

    # Test unsuccessful HTTP responses
    @patch(
        "gemini_client.load_api_key",
        return_value="test-api-key"
    )
    @patch("gemini_client.httpx.post")
    def test_unsuccessful_http_responses(
        self,
        mock_post,
        mock_key
    ):

        status_codes = [
            400,
            401,
            403,
            404,
            429,
            500,
            503
        ]

        for status_code in status_codes:

            with self.subTest(status=status_code):

                mock_post.reset_mock()

                mock_post.return_value = httpx.Response(
                    status_code
                )

                with self.assertRaises(
                    GeminiRequestError
                ) as context:

                    generate_content("Test prompt")

                self.assertIn(
                    str(status_code),
                    str(context.exception)
                )

                mock_post.assert_called_once()


if __name__ == "__main__":

    unittest.main()