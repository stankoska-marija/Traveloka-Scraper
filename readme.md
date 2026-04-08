# Traveloka Room Scraper

Extracts hotel room availability and pricing from Traveloka using browser automation and their internal API.

## How It Works

1. Launches a browser via Playwright and navigates to the hotel page
2. Intercepts API request headers from the browser session
3. Replays the rooms API call using the captured headers
4. Parses and saves room details (name, price, cancellation policy, breakfast, etc.) to JSON

## Setup

```bash
pip install -r requirements.txt
playwright install
```

## Usage

```bash
python main.py
```

You'll be prompted for:

- **Check-in / Check-out dates** — format `DD-MM-YYYY`
- **Hotel ID** — Traveloka's internal hotel identifier
- **Number of adults, rooms, children**
- **Currency** — e.g. `USD`, `EUR`

Results are saved to `result.json`.

## Project Structure

| File | Purpose |
|---|---|
| `MAIN.py` | Entry point — collects input and runs the pipeline |
| `API_CLIENT.py` | Browser automation and API request handling |
| `EXTRACT.py` | Fetches and parses room data from the API response |
| `UTILS.py` | Helpers — payload/deeplink builders, nested dict access, file output |