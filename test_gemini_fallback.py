import unittest
from unittest.mock import patch
import runpy

import httpx

class TestGeminiFallback(unittest.TestCase):

    def test_successful_response(self):

        # Create a simulated successful API response
        mock_response = httpx.Response(
            status_code=200,
            json={
                "candidates": [
                    {
                        "content": {
                            "parts": [
                                {
                                    "text": (
                                        "Research Paper AI Agent "
                                        "is connected."
                                    )
                                }
                            ]
                        }
                    }
                ]
            }
        )

        # Replace the real API request
        with patch("httpx.post", return_value=mock_response) as mock_post:

            # Prevent actual retry delays
            with patch("time.sleep"):

                # Use a fake API key during testing
                with patch.dict(
                    "os.environ",
                    {"GEMINI_API_KEY": "test-api-key"}
                ):

                    # Execute the Gemini generation script
                    runpy.run_path(
                        "gemini_generation_test.py",
                        run_name="__main__"
                    )

        # Verify that only one API request was made
        self.assertEqual(mock_post.call_count, 1)
    def test_retry_mechanism(self):

        # Simulate a temporary API failure
        temporary_error = httpx.Response(
            status_code=503,
            json={
                "error": {
                    "code": 503,
                    "message": "Model is temporarily unavailable.",
                    "status": "UNAVAILABLE"
                }
            }
        )

        # Simulate a successful API response
        successful_response = httpx.Response(
            status_code=200,
            json={
                "candidates": [
                    {
                        "content": {
                            "parts": [
                                {
                                    "text": (
                                        "Research Paper AI Agent "
                                        "is connected."
                                    )
                                }
                            ]
                        }
                    }
                ]
            }
        )

        # Define the sequence of simulated responses
        responses = [
            temporary_error,
            temporary_error,
            successful_response
        ]

        # Replace the real API requests
        with patch(
            "httpx.post",
            side_effect=responses
        ) as mock_post:

            with patch("time.sleep") as mock_sleep:

                with patch.dict(
                    "os.environ",
                    {"GEMINI_API_KEY": "test-api-key"}
                ):

                    runpy.run_path(
                        "gemini_generation_test.py",
                        run_name="__main__"
                    )

        # Verify that three requests were made
        self.assertEqual(mock_post.call_count, 3)

        # Verify that two retry delays occurred
        self.assertEqual(mock_sleep.call_count, 2)

        # Verify exponential backoff delays
        self.assertEqual(
            mock_sleep.call_args_list[0].args[0],
            5
        )

        self.assertEqual(
            mock_sleep.call_args_list[1].args[0],
            10
        )

        # Verify that all requests used the primary model
        for request in mock_post.call_args_list:

            requested_url = request.args[0]

            self.assertIn(
                "gemini-3.5-flash",
                requested_url
            )

    def test_automatic_model_switching(self):

        # Simulate an unavailable primary model
        temporary_error = httpx.Response(
            status_code=503,
            json={
                "error": {
                    "code": 503,
                    "message": "Model is temporarily unavailable.",
                    "status": "UNAVAILABLE"
                }
            }
        )

        # Simulate a successful fallback model
        successful_response = httpx.Response(
            status_code=200,
            json={
                "candidates": [
                    {
                        "content": {
                            "parts": [
                                {
                                    "text": (
                                        "Research Paper AI Agent "
                                        "is connected."
                                    )
                                }
                            ]
                        }
                    }
                ]
            }
        )

        # Four failures followed by one success
        responses = [
            temporary_error,
            temporary_error,
            temporary_error,
            temporary_error,
            successful_response
        ]

        # Replace actual API requests
        with patch(
            "httpx.post",
            side_effect=responses
        ) as mock_post:

            with patch("time.sleep") as mock_sleep:

                with patch.dict(
                    "os.environ",
                    {"GEMINI_API_KEY": "test-api-key"}
                ):

                    runpy.run_path(
                        "gemini_generation_test.py",
                        run_name="__main__"
                    )

        # Verify total number of API requests
        self.assertEqual(mock_post.call_count, 5)

        # Verify total number of retry delays
        self.assertEqual(mock_sleep.call_count, 3)

        # Verify exponential backoff
        actual_delays = [
            call.args[0]
            for call in mock_sleep.call_args_list
        ]

        self.assertEqual(
            actual_delays,
            [5, 10, 20]
        )

        # Verify the first four requests used the primary model
        for request in mock_post.call_args_list[:4]:

            self.assertIn(
                "gemini-3.5-flash",
                request.args[0]
            )

        # Verify the fifth request used the fallback model
        self.assertIn(
            "gemini-3.8-flash",
            mock_post.call_args_list[4].args[0]
        )
    def test_permanent_error(self):

        # Simulate an authentication failure
        permanent_error = httpx.Response(
            status_code=401,
            json={
                "error": {
                    "code": 401,
                    "message": "Invalid authentication credentials.",
                    "status": "UNAUTHENTICATED"
                }
            }
        )

        # Replace the actual API request
        with patch(
            "httpx.post",
            return_value=permanent_error
        ) as mock_post:

            with patch("time.sleep") as mock_sleep:

                with patch.dict(
                    "os.environ",
                    {"GEMINI_API_KEY": "test-api-key"}
                ):

                    # Expect the program to terminate
                    with self.assertRaises(SystemExit) as exit_error:

                        runpy.run_path(
                            "gemini_generation_test.py",
                            run_name="__main__"
                        )

        # Verify the program exited with error code 1
        self.assertEqual(exit_error.exception.code, 1)

        # Verify only one API request was made
        self.assertEqual(mock_post.call_count, 1)

        # Verify no retry delays occurred
        mock_sleep.assert_not_called()

        # Verify only the primary model was requested
        self.assertIn(
            "gemini-3.5-flash",
            mock_post.call_args.args[0]
        )
    def test_temporary_rate_limit(self):

        # Simulate a temporary rate limit
        rate_limit_error = httpx.Response(
            status_code=429,
            json={
                "error": {
                    "code": 429,
                    "message": "Too many requests per minute.",
                    "status": "RESOURCE_EXHAUSTED"
                }
            }
        )

        # Simulate a successful response
        successful_response = httpx.Response(
            status_code=200,
            json={
                "candidates": [
                    {
                        "content": {
                            "parts": [
                                {
                                    "text": (
                                        "Research Paper AI Agent "
                                        "is connected."
                                    )
                                }
                            ]
                        }
                    }
                ]
            }
        )

        # Temporary failure followed by success
        responses = [
            rate_limit_error,
            successful_response
        ]

        # Replace actual API requests
        with patch(
            "httpx.post",
            side_effect=responses
        ) as mock_post:

            with patch("time.sleep") as mock_sleep:

                with patch.dict(
                    "os.environ",
                    {"GEMINI_API_KEY": "test-api-key"}
                ):

                    runpy.run_path(
                        "gemini_generation_test.py",
                        run_name="__main__"
                    )

        # Verify two API requests
        self.assertEqual(mock_post.call_count, 2)

        # Verify exactly one five-second delay
        mock_sleep.assert_called_once_with(5)

        # Verify both requests used the primary model
        for request in mock_post.call_args_list:

            self.assertIn(
                "gemini-3.5-flash",
                request.args[0]
            )
    def test_exhausted_daily_quota(self):

        # Simulate an exhausted daily quota
        quota_error = httpx.Response(
            status_code=429,
            json={
                "error": {
                    "code": 429,
                    "message": "Daily quota exceeded.",
                    "status": "RESOURCE_EXHAUSTED"
                }
            }
        )

        # Replace the actual API request
        with patch(
            "httpx.post",
            return_value=quota_error
        ) as mock_post:

            with patch("time.sleep") as mock_sleep:

                with patch.dict(
                    "os.environ",
                    {"GEMINI_API_KEY": "test-api-key"}
                ):

                    # Expect the program to terminate
                    with self.assertRaises(SystemExit) as exit_error:

                        runpy.run_path(
                            "gemini_generation_test.py",
                            run_name="__main__"
                        )

        # Verify the program exited with error code 1
        self.assertEqual(exit_error.exception.code, 1)

        # Verify only one API request was made
        self.assertEqual(mock_post.call_count, 1)

        # Verify no retry delays occurred
        mock_sleep.assert_not_called()

        # Verify the program did not switch models
        self.assertIn(
            "gemini-3.5-flash",
            mock_post.call_args.args[0]
        )
    def test_network_timeout(self):

        # Simulate a network timeout
        timeout_error = httpx.ReadTimeout(
            "The request timed out."
        )

        # Simulate a successful API response
        successful_response = httpx.Response(
            status_code=200,
            json={
                "candidates": [
                    {
                        "content": {
                            "parts": [
                                {
                                    "text": (
                                        "Research Paper AI Agent "
                                        "is connected."
                                    )
                                }
                            ]
                        }
                    }
                ]
            }
        )

        # Network timeout followed by success
        responses = [
            timeout_error,
            successful_response
        ]

        # Replace actual API requests
        with patch(
            "httpx.post",
            side_effect=responses
        ) as mock_post:

            with patch("time.sleep") as mock_sleep:

                with patch.dict(
                    "os.environ",
                    {"GEMINI_API_KEY": "test-api-key"}
                ):

                    runpy.run_path(
                        "gemini_generation_test.py",
                        run_name="__main__"
                    )

        # Verify two API attempts
        self.assertEqual(mock_post.call_count, 2)

        # Verify one five-second retry delay
        mock_sleep.assert_called_once_with(5)

        # Verify both attempts used the primary model
        for request in mock_post.call_args_list:

            self.assertIn(
                "gemini-3.5-flash",
                request.args[0]
            )
    def test_connection_failure(self):

        # Simulate a connection failure
        connection_error = httpx.ConnectError(
            "Unable to connect to the server."
        )

        # Simulate a successful API response
        successful_response = httpx.Response(
            status_code=200,
            json={
                "candidates": [
                    {
                        "content": {
                            "parts": [
                                {
                                    "text": (
                                        "Research Paper AI Agent "
                                        "is connected."
                                    )
                                }
                            ]
                        }
                    }
                ]
            }
        )

        # Connection failure followed by success
        responses = [
            connection_error,
            successful_response
        ]

        # Replace actual API requests
        with patch(
            "httpx.post",
            side_effect=responses
        ) as mock_post:

            with patch("time.sleep") as mock_sleep:

                with patch.dict(
                    "os.environ",
                    {"GEMINI_API_KEY": "test-api-key"}
                ):

                    runpy.run_path(
                        "gemini_generation_test.py",
                        run_name="__main__"
                    )

        # Verify two API attempts
        self.assertEqual(mock_post.call_count, 2)

        # Verify one five-second retry delay
        mock_sleep.assert_called_once_with(5)

        # Verify both attempts used the primary model
        for request in mock_post.call_args_list:

            self.assertIn(
                "gemini-3.5-flash",
                request.args[0]
            )
    def test_persistent_network_failure(self):

        # Simulate a persistent connection failure
        connection_error = httpx.ConnectError(
            "Unable to connect to the server."
        )

        # Every API attempt will raise a connection error
        with patch(
            "httpx.post",
            side_effect=connection_error
        ) as mock_post:

            with patch("time.sleep") as mock_sleep:

                with patch.dict(
                    "os.environ",
                    {"GEMINI_API_KEY": "test-api-key"}
                ):

                    # Expect the program to terminate
                    with self.assertRaises(SystemExit) as exit_error:

                        runpy.run_path(
                            "gemini_generation_test.py",
                            run_name="__main__"
                        )

        # Verify the program exited safely
        self.assertEqual(exit_error.exception.code, 1)

        # Verify eight API attempts
        self.assertEqual(mock_post.call_count, 8)

        # Verify six retry delays
        self.assertEqual(mock_sleep.call_count, 6)

        # Retrieve all simulated retry delays
        actual_delays = [
            call.args[0]
            for call in mock_sleep.call_args_list
        ]

        # Verify exponential backoff resets for each model
        self.assertEqual(
            actual_delays,
            [5, 10, 20, 5, 10, 20]
        )

        # Verify the first four attempts used the primary model
        for request in mock_post.call_args_list[:4]:

            self.assertIn(
                "gemini-3.5-flash",
                request.args[0]
            )

        # Verify the last four attempts used the secondary model
        for request in mock_post.call_args_list[4:]:

            self.assertIn(
                "gemini-3.8-flash",
                request.args[0]
            )
    def test_model_unavailable(self):

        # Simulate an unavailable primary model
        model_error = httpx.Response(
            status_code=404,
            json={
                "error": {
                    "code": 404,
                    "message": "Requested model is no longer available.",
                    "status": "NOT_FOUND"
                }
            }
        )

        # Simulate a successful fallback model
        successful_response = httpx.Response(
            status_code=200,
            json={
                "candidates": [
                    {
                        "content": {
                            "parts": [
                                {
                                    "text": (
                                        "Research Paper AI Agent "
                                        "is connected."
                                    )
                                }
                            ]
                        }
                    }
                ]
            }
        )

        # Unavailable model followed by success
        responses = [
            model_error,
            successful_response
        ]

        # Replace actual API requests
        with patch(
            "httpx.post",
            side_effect=responses
        ) as mock_post:

            with patch("time.sleep") as mock_sleep:

                with patch.dict(
                    "os.environ",
                    {"GEMINI_API_KEY": "test-api-key"}
                ):

                    runpy.run_path(
                        "gemini_generation_test.py",
                        run_name="__main__"
                    )

        # Verify exactly two API requests
        self.assertEqual(mock_post.call_count, 2)

        # Verify no retry delays occurred
        mock_sleep.assert_not_called()

        # Verify the first request used the primary model
        self.assertIn(
            "gemini-3.5-flash",
            mock_post.call_args_list[0].args[0]
        )

        # Verify the second request used the fallback model
        self.assertIn(
            "gemini-3.8-flash",
            mock_post.call_args_list[1].args[0]
        )
    def test_all_models_unavailable(self):

        # Simulate a persistent HTTP 503 error
        temporary_error = httpx.Response(
            status_code=503,
            json={
                "error": {
                    "code": 503,
                    "message": "Model is temporarily unavailable.",
                    "status": "UNAVAILABLE"
                }
            }
        )

        # Every API request returns HTTP 503
        with patch(
            "httpx.post",
            return_value=temporary_error
        ) as mock_post:

            with patch("time.sleep") as mock_sleep:

                with patch.dict(
                    "os.environ",
                    {"GEMINI_API_KEY": "test-api-key"}
                ):

                    # Expect the program to terminate
                    with self.assertRaises(SystemExit) as exit_error:

                        runpy.run_path(
                            "gemini_generation_test.py",
                            run_name="__main__"
                        )

        # Verify the program exited with error code 1
        self.assertEqual(exit_error.exception.code, 1)

        # Verify eight API requests
        self.assertEqual(mock_post.call_count, 8)

        # Verify six retry delays
        self.assertEqual(mock_sleep.call_count, 6)

        # Retrieve all retry delays
        actual_delays = [
            call.args[0]
            for call in mock_sleep.call_args_list
        ]

        # Verify exponential backoff
        self.assertEqual(
            actual_delays,
            [5, 10, 20, 5, 10, 20]
        )

        # Verify the first four requests used the primary model
        for request in mock_post.call_args_list[:4]:

            self.assertIn(
                "gemini-3.5-flash",
                request.args[0]
            )

        # Verify the last four requests used the secondary model
        for request in mock_post.call_args_list[4:]:

            self.assertIn(
                "gemini-3.8-flash",
                request.args[0]
            )
    def test_bad_request(self):

        # Simulate an invalid API request
        bad_request_error = httpx.Response(
            status_code=400,
            json={
                "error": {
                    "code": 400,
                    "message": "Invalid request payload.",
                    "status": "INVALID_ARGUMENT"
                }
            }
        )

        # Replace the actual API request
        with patch(
            "httpx.post",
            return_value=bad_request_error
        ) as mock_post:

            with patch("time.sleep") as mock_sleep:

                with patch.dict(
                    "os.environ",
                    {"GEMINI_API_KEY": "test-api-key"}
                ):

                    # Expect the program to terminate
                    with self.assertRaises(SystemExit) as exit_error:

                        runpy.run_path(
                            "gemini_generation_test.py",
                            run_name="__main__"
                        )

        # Verify the program exited with error code 1
        self.assertEqual(exit_error.exception.code, 1)

        # Verify only one API request was made
        self.assertEqual(mock_post.call_count, 1)

        # Verify no retry delays occurred
        mock_sleep.assert_not_called()

        # Verify the program did not switch models
        self.assertIn(
            "gemini-3.5-flash",
            mock_post.call_args.args[0]
        )
    def test_permission_denied(self):

        # Simulate a permission denied error
        permission_error = httpx.Response(
            status_code=403,
            json={
                "error": {
                    "code": 403,
                    "message": "Permission denied.",
                    "status": "PERMISSION_DENIED"
                }
            }
        )

        # Replace the actual API request
        with patch(
            "httpx.post",
            return_value=permission_error
        ) as mock_post:

            with patch("time.sleep") as mock_sleep:

                with patch.dict(
                    "os.environ",
                    {"GEMINI_API_KEY": "test-api-key"}
                ):

                    # Expect the program to terminate
                    with self.assertRaises(SystemExit) as exit_error:

                        runpy.run_path(
                            "gemini_generation_test.py",
                            run_name="__main__"
                        )

        # Verify the program exited with error code 1
        self.assertEqual(exit_error.exception.code, 1)

        # Verify only one API request was made
        self.assertEqual(mock_post.call_count, 1)

        # Verify no retry delays occurred
        mock_sleep.assert_not_called()

        # Verify the program did not switch models
        self.assertIn(
            "gemini-3.5-flash",
            mock_post.call_args.args[0]
        )
    def test_missing_candidates(self):

        # Simulate a successful HTTP response
        # without any response candidates
        invalid_response = httpx.Response(
            status_code=200,
            json={}
        )

        # Replace the actual API request
        with patch(
            "httpx.post",
            return_value=invalid_response
        ) as mock_post:

            with patch("time.sleep") as mock_sleep:

                with patch.dict(
                    "os.environ",
                    {"GEMINI_API_KEY": "test-api-key"}
                ):

                    # Expect the program to terminate
                    with self.assertRaises(SystemExit) as exit_error:

                        runpy.run_path(
                            "gemini_generation_test.py",
                            run_name="__main__"
                        )

        # Verify the program exited with error code 1
        self.assertEqual(exit_error.exception.code, 1)

        # Verify only one API request was made
        self.assertEqual(mock_post.call_count, 1)

        # Verify no retry delays occurred
        mock_sleep.assert_not_called()

        # Verify the program did not switch models
        self.assertIn(
            "gemini-3.5-flash",
            mock_post.call_args.args[0]
        )
    def test_empty_generated_text(self):

        # Simulate a response containing empty text
        empty_response = httpx.Response(
            status_code=200,
            json={
                "candidates": [
                    {
                        "content": {
                            "parts": [
                                {
                                    "text": "   "
                                }
                            ]
                        }
                    }
                ]
            }
        )

        # Replace the actual API request
        with patch(
            "httpx.post",
            return_value=empty_response
        ) as mock_post:

            with patch("time.sleep") as mock_sleep:

                with patch.dict(
                    "os.environ",
                    {"GEMINI_API_KEY": "test-api-key"}
                ):

                    # Expect the program to terminate
                    with self.assertRaises(SystemExit) as exit_error:

                        runpy.run_path(
                            "gemini_generation_test.py",
                            run_name="__main__"
                        )

        # Verify the program exited with error code 1
        self.assertEqual(exit_error.exception.code, 1)

        # Verify only one API request was made
        self.assertEqual(mock_post.call_count, 1)

        # Verify no retry delays occurred
        mock_sleep.assert_not_called()

        # Verify the program did not switch models
        self.assertIn(
            "gemini-3.5-flash",
            mock_post.call_args.args[0]
        )
    def test_invalid_json_response(self):

        # Simulate a malformed JSON response
        invalid_response = httpx.Response(
            status_code=200,
            content='{"candidates":',
            headers={
                "Content-Type": "application/json"
            }
        )

        # Replace the actual API request
        with patch(
            "httpx.post",
            return_value=invalid_response
        ) as mock_post:

            with patch("time.sleep") as mock_sleep:

                with patch.dict(
                    "os.environ",
                    {"GEMINI_API_KEY": "test-api-key"}
                ):

                    # Expect the program to terminate
                    with self.assertRaises(SystemExit) as exit_error:

                        runpy.run_path(
                            "gemini_generation_test.py",
                            run_name="__main__"
                        )

        # Verify the program exited with error code 1
        self.assertEqual(exit_error.exception.code, 1)

        # Verify only one API request was made
        self.assertEqual(mock_post.call_count, 1)

        # Verify no retry delays occurred
        mock_sleep.assert_not_called()

        # Verify the program did not switch models
        self.assertIn(
            "gemini-3.5-flash",
            mock_post.call_args.args[0]
        )
    def test_unexpected_response_structure(self):

        # Define multiple invalid response structures
        invalid_structures = {

            "Invalid top-level response": [
                "unexpected", "response"
            ],

            "Invalid candidates": {
                "candidates": "unexpected value"
            },

            "Invalid candidate": {
                "candidates": [123]
            },

            "Invalid content": {
                "candidates": [
                    {"content": None}
                ]
            },

            "Invalid parts": {
                "candidates": [
                    {
                        "content": {
                            "parts": "unexpected value"
                        }
                    }
                ]
            },

            "Invalid response part": {
                "candidates": [
                    {
                        "content": {
                            "parts": [123]
                        }
                    }
                ]
            },

            "Invalid text data type": {
                "candidates": [
                    {
                        "content": {
                            "parts": [
                                {"text": 123}
                            ]
                        }
                    }
                ]
            }
        }

        # Test each invalid response structure
        for case_name, response_data in invalid_structures.items():

            with self.subTest(case=case_name):

                # Simulate the invalid API response
                invalid_response = httpx.Response(
                    status_code=200,
                    json=response_data
                )

                with patch(
                    "httpx.post",
                    return_value=invalid_response
                ) as mock_post:

                    with patch("time.sleep") as mock_sleep:

                        with patch.dict(
                            "os.environ",
                            {"GEMINI_API_KEY": "test-api-key"}
                        ):

                            with self.assertRaises(SystemExit) as exit_error:

                                runpy.run_path(
                                    "gemini_generation_test.py",
                                    run_name="__main__"
                                )

                # Verify safe termination
                self.assertEqual(exit_error.exception.code, 1)

                # Verify only one API request
                self.assertEqual(mock_post.call_count, 1)

                # Verify no retry delays
                mock_sleep.assert_not_called()

                # Verify no model switching
                self.assertIn(
                    "gemini-3.5-flash",
                    mock_post.call_args.args[0]
                )
if __name__ == "__main__":
    unittest.main()