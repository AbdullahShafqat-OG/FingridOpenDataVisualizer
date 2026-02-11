"""
Fingrid Open Data Visualizer - Main Application

A Python application to retrieve and display electricity data from
the Fingrid Open Data API in a user-friendly terminal interface.
"""

import sys
import logging
from datetime import datetime, timedelta, UTC
from typing import Optional

from src.config import Config, ConfigurationError
from src.api_client import (
    FingridAPIClient,
    FingridAPIError,
    RateLimitError,
    AuthenticationError,
    DatasetNotFoundError
)
from src.data_processor import DataProcessor, DataValidationError
from src.display import Display

logger = logging.getLogger(__name__)


class FingridApp:
    """Main application class."""

    def __init__(self):
        """Initialize the application."""
        self.display = Display()
        self.api_client = None
        self.data_processor = DataProcessor()

    def run(self):
        """Run the main application loop."""
        try:
            # Show welcome banner
            self.display.show_welcome()

            # Initialize and validate configuration
            self._initialize_config()

            # Main application loop
            while True:
                try:
                    # Show dataset menu and get selection
                    dataset_id = self.display.show_dataset_menu(Config.DATASETS)

                    # Get dataset info
                    dataset_info = Config.get_dataset_info(dataset_id)

                    # Get time range from user
                    start_time, end_time = self._get_time_range()

                    # Fetch data
                    self._fetch_and_display_data(
                        dataset_id,
                        dataset_info,
                        start_time,
                        end_time
                    )

                    # Ask if user wants to continue
                    self.display.print_separator()
                    if not self.display.prompt_yes_no(
                        "Do you want to fetch more data?",
                        default=True
                    ):
                        self.display.show_info("\nThank you for using Fingrid Open Data Visualizer!")
                        break

                except KeyboardInterrupt:
                    self.display.show_info("\n\nOperation cancelled by user.")
                    if not self.display.prompt_yes_no(
                        "Do you want to continue?",
                        default=True
                    ):
                        break

        except ConfigurationError as e:
            self.display.show_error(str(e))
            sys.exit(1)

        except KeyboardInterrupt:
            self.display.show_info("\n\nGoodbye!")
            sys.exit(0)

        except Exception as e:
            logger.exception("Unexpected error in main application")
            self.display.show_error(f"Unexpected error: {str(e)}")
            sys.exit(1)

    def _initialize_config(self):
        """Initialize and validate configuration."""
        try:
            # Validate API key
            Config.validate_api_key()

            # Initialize API client
            self.api_client = FingridAPIClient()

            self.display.show_success("Configuration validated successfully")
            logger.info("Application initialized successfully")

        except ConfigurationError as e:
            logger.error(f"Configuration error: {str(e)}")
            raise

    def _get_time_range(self) -> tuple[str, str]:
        """
        Get time range from user input.

        Returns:
            Tuple of (start_time, end_time) in ISO 8601 format
        """
        self.display.print_separator()
        self.display.show_info("Enter time range for data retrieval:")
        self.display.show_info("Format: YYYY-MM-DD HH:MM or use relative time (e.g., '1 day ago', 'now')")
        self.display.show_info("Note: Maximum time range is typically 31 days\n")

        while True:
            try:
                # Get start time
                start_input = self.display.prompt_text(
                    "Start time",
                    default="24 hours ago"
                )
                start_time = self._parse_time_input(start_input)

                # Get end time
                end_input = self.display.prompt_text(
                    "End time",
                    default="now"
                )
                end_time = self._parse_time_input(end_input)

                # Validate time range
                if start_time >= end_time:
                    self.display.show_error(
                        "Start time must be before end time. Please try again."
                    )
                    continue

                # Check if range is too large (more than 31 days)
                if (end_time - start_time).days > 31:
                    self.display.show_warning(
                        "Time range is larger than 31 days. "
                        "Some datasets may limit the data returned."
                    )

                # Convert to ISO 8601 format for API
                start_time_str = start_time.strftime('%Y-%m-%dT%H:%M:%SZ')
                end_time_str = end_time.strftime('%Y-%m-%dT%H:%M:%SZ')

                return start_time_str, end_time_str

            except ValueError as e:
                self.display.show_error(f"Invalid time format: {str(e)}")
            except KeyboardInterrupt:
                raise

    def _parse_time_input(self, time_input: str) -> datetime:
        """
        Parse user time input into datetime object.

        Args:
            time_input: User time input string

        Returns:
            Parsed datetime object

        Raises:
            ValueError: If time input is invalid
        """
        time_input = time_input.strip().lower()

        # Handle relative time expressions
        if time_input == "now":
            return datetime.now(UTC)

        # Handle "X hours/days/weeks ago"
        if "ago" in time_input:
            parts = time_input.replace("ago", "").strip().split()
            if len(parts) == 2:
                try:
                    value = int(parts[0])
                    unit = parts[1].rstrip('s')  # Remove plural 's'

                    if unit == "minute":
                        return datetime.now(UTC) - timedelta(minutes=value)
                    elif unit == "hour":
                        return datetime.now(UTC) - timedelta(hours=value)
                    elif unit == "day":
                        return datetime.now(UTC) - timedelta(days=value)
                    elif unit == "week":
                        return datetime.now(UTC) - timedelta(weeks=value)
                except ValueError:
                    pass

        # Try to parse as datetime string
        try:
            # Try with time
            return datetime.strptime(time_input, '%Y-%m-%d %H:%M')
        except ValueError:
            try:
                # Try without time (assume midnight)
                return datetime.strptime(time_input, '%Y-%m-%d')
            except ValueError:
                raise ValueError(
                    f"Could not parse time '{time_input}'. "
                    "Use format 'YYYY-MM-DD HH:MM' or relative time like '1 day ago'"
                )

    def _fetch_and_display_data(
        self,
        dataset_id: int,
        dataset_info: dict,
        start_time: str,
        end_time: str
    ):
        """
        Fetch data from API and display results.

        Args:
            dataset_id: Dataset ID
            dataset_info: Dataset information dictionary
            start_time: Start time in ISO 8601 format
            end_time: End time in ISO 8601 format
        """
        try:
            # Show loading indicator
            with self.display.show_loading() as progress:
                task = progress.add_task(
                    f"Fetching data for {dataset_info['name']}...",
                    total=None
                )

                # Fetch data from API
                response_data = self.api_client.get_dataset_data(
                    dataset_id=dataset_id,
                    start_time=start_time,
                    end_time=end_time
                )

                progress.update(task, description="Processing data...")

                # Process data
                processed_data = self.data_processor.process_api_response(response_data)

                # Validate data
                self.data_processor.validate_data(processed_data)

            # Check if data is empty
            if not processed_data:
                self.display.show_warning(
                    "No data available for the selected time range."
                )
                return

            # Format data for display
            unit = dataset_info.get('unit', '')
            formatted_data = self.data_processor.format_for_display(
                processed_data,
                unit=unit
            )

            # Calculate statistics
            stats = self.data_processor.calculate_statistics(processed_data)

            # Display results
            self.display.show_data_table(
                data=formatted_data,
                title=dataset_info['name']
            )

            self.display.show_statistics(stats, unit=unit)

            self.display.show_success(
                f"Successfully retrieved {len(processed_data)} records"
            )

        except AuthenticationError as e:
            logger.error(f"Authentication error: {str(e)}")
            self.display.show_error(
                f"Authentication failed: {str(e)}\n"
                "Please check your API key in the .env file."
            )

        except DatasetNotFoundError as e:
            logger.error(f"Dataset not found: {str(e)}")
            self.display.show_error(
                f"Dataset not found: {str(e)}\n"
                "Please select a valid dataset ID."
            )

        except RateLimitError as e:
            logger.error(f"Rate limit exceeded: {str(e)}")
            self.display.show_error(
                f"Rate limit exceeded: {str(e)}\n"
                "Please wait a moment before making another request."
            )

        except DataValidationError as e:
            logger.error(f"Data validation error: {str(e)}")
            self.display.show_error(
                f"Data validation failed: {str(e)}\n"
                "The data received from the API is invalid."
            )

        except FingridAPIError as e:
            logger.error(f"API error: {str(e)}")
            self.display.show_error(
                f"API request failed: {str(e)}\n"
                "Please check your internet connection and try again."
            )

        except Exception as e:
            logger.exception("Unexpected error fetching data")
            self.display.show_error(
                f"Unexpected error: {str(e)}\n"
                "Please try again or check the logs for details."
            )


def main():
    """Application entry point."""
    try:
        app = FingridApp()
        app.run()
    except KeyboardInterrupt:
        print("\n\nGoodbye!")
        sys.exit(0)


if __name__ == "__main__":
    main()
