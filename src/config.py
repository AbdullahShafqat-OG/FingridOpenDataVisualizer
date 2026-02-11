"""
Configuration module for Fingrid Open Data Visualizer.

Handles environment variables, API configuration, and dataset definitions.
"""

import os
import logging
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables from .env file
env_path = Path(__file__).parent.parent / '.env'
load_dotenv(dotenv_path=env_path)

# Configure logging (only to file, not console, to keep Rich UI clean)
logging.basicConfig(
    level=logging.INFO,
    format='[%(asctime)s] %(levelname)s - %(name)s - %(message)s',
    handlers=[
        logging.FileHandler('fingrid_app.log')
    ]
)

logger = logging.getLogger(__name__)


class ConfigurationError(Exception):
    """Raised when configuration is invalid or missing."""
    pass


class Config:
    """Application configuration."""

    # API Configuration
    API_BASE_URL = "https://data.fingrid.fi/api"
    API_KEY = os.getenv('FINGRID_API_KEY')

    # Rate Limits
    DAILY_REQUEST_LIMIT = 10000
    MINUTE_REQUEST_LIMIT = 10

    # Request Configuration
    REQUEST_TIMEOUT = 30  # seconds
    MAX_RETRIES = 3
    RETRY_DELAY = 1  # seconds

    # Popular Datasets
    DATASETS = {
        192: {
            'name': 'Total Electricity Production',
            'description': 'Total electricity production in Finland (MW)',
            'unit': 'MW',
            'update_interval': '3 minutes'
        },
        193: {
            'name': 'Electricity Consumption',
            'description': 'Total electricity consumption in Finland (MW)',
            'unit': 'MW',
            'update_interval': '3 minutes'
        },
        191: {
            'name': 'Hydropower Generation',
            'description': 'Hydropower electricity generation (MW)',
            'unit': 'MW',
            'update_interval': '3 minutes'
        },
        181: {
            'name': 'Nuclear Power Generation',
            'description': 'Nuclear power electricity generation (MW)',
            'unit': 'MW',
            'update_interval': '3 minutes'
        },
        188: {
            'name': 'Wind Power Generation',
            'description': 'Wind power electricity generation (MW)',
            'unit': 'MW',
            'update_interval': '3 minutes'
        },
        180: {
            'name': 'Finland-Estonia Transmission',
            'description': 'Electricity transmission between Finland and Estonia (MW)',
            'unit': 'MW',
            'update_interval': '3 minutes'
        },
        177: {
            'name': 'Real-time Frequency',
            'description': 'Grid frequency in real-time (Hz)',
            'unit': 'Hz',
            'update_interval': '3 minutes'
        },
        265: {
            'name': 'CO2 Emissions (Consumed)',
            'description': 'CO2 emissions from consumed electricity (g/kWh)',
            'unit': 'g/kWh',
            'update_interval': '3 minutes'
        },
        266: {
            'name': 'CO2 Emissions (Produced)',
            'description': 'CO2 emissions from produced electricity (g/kWh)',
            'unit': 'g/kWh',
            'update_interval': '3 minutes'
        },
        245: {
            'name': 'Wind Power Forecast',
            'description': 'Wind power production forecast (MW)',
            'unit': 'MW',
            'update_interval': 'Hourly'
        },
        209: {
            'name': 'Power System State',
            'description': 'Finnish power system state (1=normal, 2=endangered, 3=disturbed)',
            'unit': 'State',
            'update_interval': '3 minutes'
        },
        87: {
            'name': 'Day-ahead Spot Price',
            'description': 'Day-ahead electricity spot price (€/MWh)',
            'unit': '€/MWh',
            'update_interval': 'Hourly'
        }
    }

    @classmethod
    def validate_api_key(cls):
        """Validate that API key is configured."""
        if not cls.API_KEY or cls.API_KEY == 'your_api_key_here':
            logger.error("API key not configured")
            raise ConfigurationError(
                "Fingrid API key not found or invalid.\n"
                "Please create a .env file with your API key:\n"
                "1. Copy .env.example to .env\n"
                "2. Get your API key from https://data.fingrid.fi\n"
                "3. Add your key to the .env file"
            )
        logger.info("API key validated successfully")
        return True

    @classmethod
    def get_dataset_info(cls, dataset_id):
        """Get information about a specific dataset."""
        return cls.DATASETS.get(dataset_id)

    @classmethod
    def get_all_datasets(cls):
        """Get all available datasets."""
        return cls.DATASETS
