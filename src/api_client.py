"""
API client module for Fingrid Open Data API.

Handles all HTTP requests to the Fingrid API with proper error handling,
retry logic, and rate limit management.
"""

import time
import logging
import requests
from typing import Dict, Any, Optional

from .config import Config, ConfigurationError

logger = logging.getLogger(__name__)


class FingridAPIError(Exception):
    """Base exception for Fingrid API errors."""
    pass


class RateLimitError(FingridAPIError):
    """Raised when API rate limit is exceeded."""
    pass


class AuthenticationError(FingridAPIError):
    """Raised when API authentication fails."""
    pass


class DatasetNotFoundError(FingridAPIError):
    """Raised when dataset ID is not found."""
    pass


class FingridAPIClient:
    """Client for interacting with Fingrid Open Data API."""

    def __init__(self, api_key: Optional[str] = None):
        """
        Initialize the API client.

        Args:
            api_key: Fingrid API key. If not provided, reads from Config.

        Raises:
            ConfigurationError: If API key is missing or invalid.
        """
        self.api_key = api_key or Config.API_KEY
        if not self.api_key or self.api_key == 'your_api_key_here':
            raise ConfigurationError("Invalid or missing API key")

        self.base_url = Config.API_BASE_URL
        self.timeout = Config.REQUEST_TIMEOUT
        self.max_retries = Config.MAX_RETRIES
        self.retry_delay = Config.RETRY_DELAY

        logger.info("FingridAPIClient initialized")

    def get_dataset_data(
        self,
        dataset_id: int,
        start_time: str,
        end_time: str,
        format: str = 'json',
        page_size: int = 10000
    ) -> Dict[str, Any]:
        """
        Fetch data for a specific dataset.

        Args:
            dataset_id: Dataset ID from Fingrid
            start_time: Start time in ISO 8601 format (YYYY-MM-DDTHH:MM:SSZ)
            end_time: End time in ISO 8601 format (YYYY-MM-DDTHH:MM:SSZ)
            format: Response format (json, csv, xml)
            page_size: Maximum number of records to return

        Returns:
            Dictionary containing the API response

        Raises:
            FingridAPIError: If the API request fails
            RateLimitError: If rate limit is exceeded
            AuthenticationError: If authentication fails
            DatasetNotFoundError: If dataset is not found
        """
        endpoint = f"/datasets/{dataset_id}/data"
        params = {
            'startTime': start_time,
            'endTime': end_time,
            'format': format,
            'pageSize': page_size,
            'sortBy': 'startTime',
            'sortOrder': 'asc'
        }

        logger.info(
            f"Fetching data for dataset {dataset_id} "
            f"from {start_time} to {end_time}"
        )

        try:
            response_data = self._make_request(endpoint, params)
            logger.info(
                f"Successfully fetched data for dataset {dataset_id}. "
                f"Records: {len(response_data.get('data', []))}"
            )
            return response_data
        except Exception as e:
            logger.error(f"Failed to fetch data for dataset {dataset_id}: {str(e)}")
            raise

    def _make_request(
        self,
        endpoint: str,
        params: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Make HTTP request to Fingrid API with retry logic.

        Args:
            endpoint: API endpoint path
            params: Query parameters

        Returns:
            Parsed JSON response

        Raises:
            FingridAPIError: If all retry attempts fail
            RateLimitError: If rate limit is exceeded
            AuthenticationError: If authentication fails
            DatasetNotFoundError: If dataset is not found
        """
        url = f"{self.base_url}{endpoint}"
        headers = {
            'x-api-key': self.api_key,
            'Accept': 'application/json'
        }

        for attempt in range(self.max_retries):
            try:
                logger.debug(
                    f"Making request (attempt {attempt + 1}/{self.max_retries}): "
                    f"GET {url} with params {params}"
                )

                response = requests.get(
                    url,
                    headers=headers,
                    params=params,
                    timeout=self.timeout
                )

                # Log response details
                logger.debug(
                    f"Response: Status {response.status_code}, "
                    f"Headers: {dict(response.headers)}"
                )

                # Handle different status codes
                if response.status_code == 200:
                    return response.json()

                elif response.status_code == 401:
                    raise AuthenticationError(
                        "Authentication failed. Please check your API key."
                    )

                elif response.status_code == 404:
                    raise DatasetNotFoundError(
                        f"Dataset not found. Please check the dataset ID."
                    )

                elif response.status_code == 429:
                    retry_after = int(response.headers.get('Retry-After', 60))
                    raise RateLimitError(
                        f"Rate limit exceeded. Please wait {retry_after} seconds."
                    )

                elif response.status_code >= 500:
                    logger.warning(
                        f"Server error {response.status_code}. "
                        f"Retrying in {self.retry_delay} seconds..."
                    )
                    if attempt < self.max_retries - 1:
                        time.sleep(self.retry_delay * (attempt + 1))  # Exponential backoff
                        continue
                    raise FingridAPIError(
                        f"Server error: {response.status_code} - {response.text}"
                    )

                else:
                    raise FingridAPIError(
                        f"API request failed with status {response.status_code}: "
                        f"{response.text}"
                    )

            except requests.exceptions.Timeout:
                logger.warning(f"Request timeout (attempt {attempt + 1})")
                if attempt < self.max_retries - 1:
                    time.sleep(self.retry_delay)
                    continue
                raise FingridAPIError(
                    "Request timeout. Please check your internet connection."
                )

            except requests.exceptions.ConnectionError:
                logger.warning(f"Connection error (attempt {attempt + 1})")
                if attempt < self.max_retries - 1:
                    time.sleep(self.retry_delay)
                    continue
                raise FingridAPIError(
                    "Connection error. Please check your internet connection."
                )

            except requests.exceptions.RequestException as e:
                logger.error(f"Request exception: {str(e)}")
                raise FingridAPIError(f"Request failed: {str(e)}")

        raise FingridAPIError("Max retries exceeded")

    def test_connection(self) -> bool:
        """
        Test API connection and authentication.

        Returns:
            True if connection is successful

        Raises:
            FingridAPIError: If connection test fails
        """
        try:
            # Try to fetch a small amount of data from a known dataset
            from datetime import datetime, timedelta, UTC
            end_time = datetime.now(UTC)
            start_time = end_time - timedelta(minutes=10)

            self.get_dataset_data(
                dataset_id=192,  # Total production
                start_time=start_time.strftime('%Y-%m-%dT%H:%M:%SZ'),
                end_time=end_time.strftime('%Y-%m-%dT%H:%M:%SZ')
            )
            logger.info("API connection test successful")
            return True
        except Exception as e:
            logger.error(f"API connection test failed: {str(e)}")
            raise
