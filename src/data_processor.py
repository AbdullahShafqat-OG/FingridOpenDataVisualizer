"""
Data processor module for Fingrid Open Data Visualizer.

Handles parsing, formatting, and statistical analysis of API response data.
"""

import logging
from datetime import datetime, UTC
from typing import Dict, List, Any, Optional
from dateutil import parser as date_parser

logger = logging.getLogger(__name__)


class DataValidationError(Exception):
    """Raised when data validation fails."""
    pass


class DataProcessor:
    """Processes and formats data from Fingrid API responses."""

    @staticmethod
    def process_api_response(response_data: Dict[str, Any]) -> List[Dict[str, Any]]:
        """
        Parse and extract data from API response.

        Args:
            response_data: Raw API response dictionary

        Returns:
            List of data records with parsed fields

        Raises:
            DataValidationError: If response structure is invalid
        """
        try:
            if not isinstance(response_data, dict):
                raise DataValidationError("Response is not a dictionary")

            # Extract data array from response
            data = response_data.get('data', [])

            if not isinstance(data, list):
                raise DataValidationError("Data field is not a list")

            if not data:
                logger.warning("No data records found in response")
                return []

            logger.info(f"Processing {len(data)} data records")
            processed_data = []

            for record in data:
                processed_record = DataProcessor._process_record(record)
                if processed_record:
                    processed_data.append(processed_record)

            return processed_data

        except Exception as e:
            logger.error(f"Failed to process API response: {str(e)}")
            raise DataValidationError(f"Response processing failed: {str(e)}")

    @staticmethod
    def _process_record(record: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """
        Process a single data record.

        Args:
            record: Single data record from API

        Returns:
            Processed record dictionary or None if invalid
        """
        try:
            # Extract fields (API may use different field names)
            start_time = record.get('startTime') or record.get('start_time')
            end_time = record.get('endTime') or record.get('end_time')
            value = record.get('value')

            if start_time is None or value is None:
                logger.debug(f"Skipping invalid record: {record}")
                return None

            # Parse timestamp
            timestamp = DataProcessor._parse_timestamp(start_time)

            return {
                'timestamp': timestamp,
                'start_time': start_time,
                'end_time': end_time,
                'value': value,
                'raw_record': record
            }

        except Exception as e:
            logger.debug(f"Failed to process record: {str(e)}")
            return None

    @staticmethod
    def _parse_timestamp(timestamp_str: str) -> datetime:
        """
        Parse timestamp string to datetime object.

        Args:
            timestamp_str: ISO 8601 timestamp string

        Returns:
            Parsed datetime object
        """
        try:
            return date_parser.parse(timestamp_str)
        except Exception as e:
            logger.warning(f"Failed to parse timestamp '{timestamp_str}': {str(e)}")
            return datetime.now(UTC)

    @staticmethod
    def format_for_display(
        data: List[Dict[str, Any]],
        unit: str = ''
    ) -> List[Dict[str, str]]:
        """
        Format data for table display.

        Args:
            data: Processed data records
            unit: Unit of measurement (MW, Hz, etc.)

        Returns:
            List of formatted records for display
        """
        formatted_data = []

        for record in data:
            timestamp = record['timestamp']
            value = record['value']

            # Format timestamp for display (local time)
            formatted_time = timestamp.strftime('%Y-%m-%d %H:%M:%S UTC')

            # Format value
            formatted_value = DataProcessor._format_value(value, unit)

            formatted_data.append({
                'Timestamp': formatted_time,
                'Value': formatted_value,
                'Unit': unit
            })

        return formatted_data

    @staticmethod
    def _format_value(value: Any, unit: str) -> str:
        """
        Format numeric value for display.

        Args:
            value: Numeric value
            unit: Unit of measurement

        Returns:
            Formatted value string
        """
        if value is None:
            return 'N/A'

        try:
            numeric_value = float(value)

            # Format based on unit type
            if unit == 'Hz':
                return f"{numeric_value:.3f}"
            elif unit in ['MW', 'MWh', '€/MWh']:
                return f"{numeric_value:,.2f}"
            elif unit in ['g/kWh']:
                return f"{numeric_value:.1f}"
            else:
                return f"{numeric_value:.2f}"

        except (ValueError, TypeError):
            return str(value)

    @staticmethod
    def calculate_statistics(data: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Calculate statistical summary of data.

        Args:
            data: Processed data records

        Returns:
            Dictionary with statistical measures
        """
        if not data:
            return {
                'count': 0,
                'min': None,
                'max': None,
                'average': None,
                'first': None,
                'last': None
            }

        try:
            # Extract numeric values
            values = []
            for record in data:
                try:
                    value = float(record['value'])
                    values.append(value)
                except (ValueError, TypeError, KeyError):
                    continue

            if not values:
                return {
                    'count': len(data),
                    'min': None,
                    'max': None,
                    'average': None,
                    'first': None,
                    'last': None
                }

            # Calculate statistics
            stats = {
                'count': len(data),
                'min': min(values),
                'max': max(values),
                'average': sum(values) / len(values),
                'first': values[0] if values else None,
                'last': values[-1] if values else None,
                'first_timestamp': data[0]['timestamp'],
                'last_timestamp': data[-1]['timestamp']
            }

            logger.debug(f"Calculated statistics: {stats}")
            return stats

        except Exception as e:
            logger.error(f"Failed to calculate statistics: {str(e)}")
            return {
                'count': len(data),
                'min': None,
                'max': None,
                'average': None,
                'first': None,
                'last': None
            }

    @staticmethod
    def validate_data(data: List[Dict[str, Any]]) -> bool:
        """
        Validate data integrity.

        Args:
            data: Processed data records

        Returns:
            True if data is valid

        Raises:
            DataValidationError: If data validation fails
        """
        if not isinstance(data, list):
            raise DataValidationError("Data must be a list")

        if not data:
            logger.warning("Data list is empty")
            return True

        # Check that records have required fields
        required_fields = ['timestamp', 'value']
        for i, record in enumerate(data):
            for field in required_fields:
                if field not in record:
                    raise DataValidationError(
                        f"Record {i} missing required field: {field}"
                    )

        logger.info(f"Data validation passed for {len(data)} records")
        return True

    @staticmethod
    def filter_data(
        data: List[Dict[str, Any]],
        start_time: Optional[datetime] = None,
        end_time: Optional[datetime] = None
    ) -> List[Dict[str, Any]]:
        """
        Filter data by time range.

        Args:
            data: Processed data records
            start_time: Start time filter
            end_time: End time filter

        Returns:
            Filtered data records
        """
        if not start_time and not end_time:
            return data

        filtered = []
        for record in data:
            timestamp = record['timestamp']

            if start_time and timestamp < start_time:
                continue
            if end_time and timestamp > end_time:
                continue

            filtered.append(record)

        logger.info(
            f"Filtered data from {len(data)} to {len(filtered)} records"
        )
        return filtered
