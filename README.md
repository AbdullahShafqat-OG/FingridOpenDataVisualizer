# Fingrid Open Data Visualizer

A Python application to retrieve and display electricity data from the Fingrid Open Data API in a beautiful, user-friendly terminal interface.

## Overview

This application provides easy access to real-time and historical electricity data from Finland's transmission system operator, Fingrid. View production, consumption, transmission, prices, emissions, and more in formatted tables with statistical summaries.

## Features

- **Interactive Dataset Selection** - Choose from 12 popular electricity datasets
- **Flexible Time Range** - Use absolute dates or relative time expressions (e.g., "24 hours ago")
- **Beautiful Tables** - Rich terminal UI with colored, formatted output
- **Statistical Summary** - Automatic calculation of min, max, average values
- **Error Handling** - Comprehensive validation and user-friendly error messages
- **Rate Limit Management** - Built-in retry logic and rate limit handling
- **Logging** - Detailed logs for debugging and monitoring

## Requirements

- **Python 3.8 or higher**
- **Internet connection**
- **Fingrid API key** (free - see Configuration section)

## Installation

### 1. Clone the Repository

```bash
git clone https://github.com/AbdullahShafqat-OG/FingridOpenDataVisualizer.git
cd FingridOpenDataVisualizer
```

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

Or install dependencies individually:

```bash
pip install requests python-dotenv rich python-dateutil
```

## Configuration

### Getting Your API Key

1. Visit [Fingrid Open Data Portal](https://data.fingrid.fi)
2. Click **"Register"** and create a free account (email only required)
3. Subscribe to the **"Open Data starter"** plan (completely free)
4. Navigate to your developer portal
5. Copy your API key

### Setting Up the API Key

1. Copy the example environment file:
   ```bash
   cp .env.example .env
   ```

2. Open `.env` in a text editor and add your API key:
   ```
   FINGRID_API_KEY=your_actual_api_key_here
   ```

3. Save the file

**Important:** Never commit your `.env` file to version control!

## Usage

### Running the Application

```bash
python main.py
```

### Example Interaction

```
╔═══════════════════════════════════════════════════════╗
║                                                       ║
║       Fingrid Open Data Visualizer                   ║
║                                                       ║
║       Electricity Data from Finland                  ║
║                                                       ║
╚═══════════════════════════════════════════════════════╝

✓ Configuration validated successfully

Available Datasets:

┌────────┬──────────────────────────────┬────────────────────────────────┬──────────────┐
│ ID     │ Name                         │ Description                    │ Update       │
├────────┼──────────────────────────────┼────────────────────────────────┼──────────────┤
│ 87     │ Day-ahead Spot Price         │ Day-ahead electricity spot...  │ Hourly       │
│ 177    │ Real-time Frequency          │ Grid frequency in real-time... │ 3 minutes    │
│ 180    │ Finland-Estonia Transmission │ Electricity transmission...    │ 3 minutes    │
│ ...    │ ...                          │ ...                            │ ...          │
└────────┴──────────────────────────────┴────────────────────────────────┴──────────────┘

Select dataset ID: 192

Enter time range for data retrieval:
Format: YYYY-MM-DD HH:MM or use relative time (e.g., '1 day ago', 'now')

Start time [24 hours ago]: 6 hours ago
End time [now]: now

╭─────────────────── Total Electricity Production ───────────────────╮
│ Timestamp              │          Value │ Unit       │
├────────────────────────┼────────────────┼────────────┤
│ 2026-02-11 05:00:00... │      8,234.50  │ MW         │
│ 2026-02-11 05:03:00... │      8,156.23  │ MW         │
│ ...                    │ ...            │ ...        │
╰────────────────────────┴────────────────┴────────────╯

╭─────────────────── Statistics ───────────────────╮
│ Data Summary:                                    │
│                                                  │
│ Records:         120                             │
│                                                  │
│ Minimum:         7,982.34 MW                     │
│ Maximum:         8,456.78 MW                     │
│ Average:         8,189.45 MW                     │
│                                                  │
│ First Value:     8,234.50 MW                     │
│ Last Value:      8,123.67 MW                     │
╰──────────────────────────────────────────────────╯

✓ Successfully retrieved 120 records

Do you want to fetch more data? [Y/n]:
```

### Time Range Input Examples

- **Absolute time:**
  - `2026-02-10 14:30`
  - `2026-02-01`

- **Relative time:**
  - `now`
  - `1 hour ago`
  - `24 hours ago`
  - `3 days ago`
  - `1 week ago`

## Available Datasets

| ID  | Name                        | Description                              | Unit    | Update Interval |
|-----|-----------------------------|------------------------------------------|---------|-----------------|
| 192 | Total Electricity Production| Total electricity production in Finland  | MW      | 3 minutes       |
| 193 | Electricity Consumption     | Total electricity consumption            | MW      | 3 minutes       |
| 191 | Hydropower Generation       | Hydropower electricity generation        | MW      | 3 minutes       |
| 181 | Nuclear Power Generation    | Nuclear power electricity generation     | MW      | 3 minutes       |
| 188 | Wind Power Generation       | Wind power electricity generation        | MW      | 3 minutes       |
| 180 | Finland-Estonia Transmission| Electricity transmission FI-EE           | MW      | 3 minutes       |
| 177 | Real-time Frequency         | Grid frequency in real-time              | Hz      | 3 minutes       |
| 265 | CO2 Emissions (Consumed)    | CO2 emissions from consumed electricity  | g/kWh   | 3 minutes       |
| 266 | CO2 Emissions (Produced)    | CO2 emissions from produced electricity  | g/kWh   | 3 minutes       |
| 245 | Wind Power Forecast         | Wind power production forecast           | MW      | Hourly          |
| 209 | Power System State          | Finnish power system state               | State   | 3 minutes       |
| 87  | Day-ahead Spot Price        | Day-ahead electricity spot price         | €/MWh   | Hourly          |

For a complete list of all 248+ available datasets, visit: [Fingrid Datasets](https://data.fingrid.fi/en/datasets)

## API Rate Limits

The Fingrid Open Data API has the following rate limits:

- **10,000 requests per day**
- **10 requests per minute**

The application automatically handles rate limiting with exponential backoff retry logic.

## Project Structure

```
FingridOpenDataVisualizer/
├── src/
│   ├── __init__.py          # Package initialization
│   ├── api_client.py        # Fingrid API client with error handling
│   ├── config.py            # Configuration and dataset definitions
│   ├── data_processor.py    # Data parsing and statistics
│   └── display.py           # Rich-based terminal UI
├── main.py                  # Application entry point
├── requirements.txt         # Python dependencies
├── .env.example            # API key template
├── .env                    # Your API key (not in git)
├── .gitignore              # Git ignore rules
└── README.md               # This file
```

## Troubleshooting

### "API key not found or invalid"

**Problem:** The application can't find your API key.

**Solution:**
1. Ensure you've created a `.env` file (not `.env.example`)
2. Check that your API key is correctly copied
3. Make sure there are no extra spaces or quotes around the key
4. Verify the `.env` file is in the project root directory

### "Authentication failed"

**Problem:** Your API key is rejected by the API.

**Solution:**
1. Log in to [Fingrid Data Portal](https://data.fingrid.fi)
2. Verify you're subscribed to the "Open Data starter" plan
3. Generate a new API key if necessary
4. Update your `.env` file with the new key

### "Connection error"

**Problem:** Cannot connect to the Fingrid API.

**Solution:**
1. Check your internet connection
2. Verify the API is online: [Fingrid API Status](https://data.fingrid.fi/en/pages/api)
3. Check if your firewall is blocking the connection
4. Try again after a few moments

### "Rate limit exceeded"

**Problem:** You've exceeded the API rate limits.

**Solution:**
1. Wait 60 seconds before making another request
2. The application will automatically retry after waiting
3. If fetching large datasets, consider smaller time ranges

### "No data available"

**Problem:** The API returns no data for your time range.

**Solution:**
1. Check that your time range is valid (start < end)
2. Try a different time range
3. Some datasets may not have historical data for all periods
4. Verify the dataset is active and collecting data

## Logging

The application creates a `fingrid_app.log` file in the project directory with detailed logs including:

- API requests and responses
- User interactions
- Errors and warnings
- Debug information

Check this file for troubleshooting issues.

## Development

### Running in Development Mode

For more detailed logging, set the log level to DEBUG in `src/config.py`:

```python
logging.basicConfig(
    level=logging.DEBUG,  # Change from INFO to DEBUG
    ...
)
```

### Adding Custom Datasets

To add more datasets to the menu, edit `src/config.py` and add entries to the `DATASETS` dictionary:

```python
DATASETS = {
    # ... existing datasets ...
    999: {
        'name': 'Custom Dataset Name',
        'description': 'Description of the dataset',
        'unit': 'MW',
        'update_interval': '3 minutes'
    }
}
```

## License

This project is open source and available for educational purposes.

**Data Source:** All data is provided by [Fingrid Oyj](https://www.fingrid.fi/) through their Open Data API.

## Credits

- **API Provider:** [Fingrid Oyj](https://www.fingrid.fi/)
- **API Documentation:** [Fingrid Open Data API](https://data.fingrid.fi/en/pages/api)
- **Developer:** Abdullah Shafqat

## Acknowledgments

Special thanks to Fingrid for providing free access to electricity data through their Open Data platform.

## Links

- [Fingrid Open Data Portal](https://data.fingrid.fi)
- [API Documentation](https://data.fingrid.fi/en/pages/api)
- [Dataset Catalog](https://data.fingrid.fi/en/datasets)
- [Fingrid Website](https://www.fingrid.fi/en/)

---

**Need help?** Check the Troubleshooting section or review the logs in `fingrid_app.log`.
