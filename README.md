# StockScan

**A lightweight barcode-based product lookup application built with Flask, Open Food Facts and Open Prices.**

StockScan lets you scan a product barcode or enter it manually to retrieve publicly available product information. It is designed as a small, locally run application with a simple dark interface and a local search history.

> **Current scope:** Product information comes from Open Food Facts. UK GBP price observations are retrieved separately from Open Prices when available. These are crowdsourced observations, not guaranteed live supermarket prices.

---

## Table of contents

- [Features](#features)
- [Preview](#preview)
- [Technology stack](#technology-stack)
- [How it works](#how-it-works)
- [Requirements](#requirements)
- [Installation](#installation)
- [Running StockScan](#running-stockscan)
- [Using a barcode scanner](#using-a-barcode-scanner)
- [Sample barcodes](#sample-barcodes)
- [API endpoints](#api-endpoints)
- [Local search history](#local-search-history)
- [Project structure](#project-structure)
- [Data source, pricing and limitations](#data-source-pricing-and-limitations)
- [Troubleshooting](#troubleshooting)
- [Development notes](#development-notes)
- [Acknowledgements](#acknowledgements)

## Features

- Look up products by EAN/UPC barcode.
- Manually enter a barcode or use a USB barcode scanner that behaves like a keyboard.
- Display product name, brand, quantity, categories and product image when available.
- Retrieve GBP price observations associated with UK locations from Open Prices.
- Show retailer/location details, observation dates and discount flags when supplied.
- Keep the ten most recent searches locally.
- Clear search history from the interface.
- Responsive dark-themed interface.
- No SQL Server, ODBC driver or external database server required.

## Preview

The main screen contains:
1. A barcode input and search action.
2. A product information panel for successful lookups.
3. A recent-searches section.

Product information is retrieved when a lookup is made. StockScan does not download or mirror the Open Food Facts product database.

## Technology stack

| Component | Technology | Responsibility |
|---|---|---|
| Backend | Python, Flask | Local web application and JSON endpoints |
| Product data | Open Food Facts API | Barcode-based product information |
| Price observations | Open Prices API | Crowdsourced GBP prices associated with UK locations |
| HTTP client | Requests | Calls the external product API |
| Local persistence | SQLite | Stores recent lookup history only |
| Frontend | HTML, CSS, JavaScript | Search interface and result rendering |

## How it works

1. The user scans or enters a barcode.
2. The browser sends the barcode to StockScan's Flask endpoint.
3. Flask requests the product record from Open Food Facts.
4. If a product is returned, StockScan displays the available fields and image.
5. The lookup is saved to the local SQLite history, including unsuccessful lookups.

**Important:** SQLite is only used for search history. Product details are not stored in SQLite.

## Requirements

- Windows, macOS or Linux.
- Python 3.10 or newer.
- Internet access for product lookups.
- A modern browser.
- Optional: a USB barcode scanner configured as a keyboard/HID device.

Check your Python installation:

```powershell
py --version
```

## Installation

### 1. Clone the repository

```powershell
git clone https://github.com/MZ-Mirzaan/StockScan.git
cd StockScan
```



### 2. Create a virtual environment

```powershell
py -m venv .venv
```

### 3. Activate the environment

PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

If PowerShell blocks script activation, allow it for the current terminal session:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
```

Command Prompt:

```bat
.venv\Scripts\activate.bat
```

### 4. Install dependencies

```powershell
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

## Running StockScan

Start the Flask application:

```powershell
python run.py
```

Open the following address in your browser:

**http://127.0.0.1:5000**

Keep the terminal open while using StockScan. Stop the application with `Ctrl+C`.

The application binds to `127.0.0.1`, meaning it is intended to be accessed from the same computer. Do not expose Flask's development server directly to the public internet.

## Using a barcode scanner

Most USB barcode scanners operate as keyboard input devices.

1. Open StockScan.
2. Click the barcode input field.
3. Scan the product.
4. The scanner should type the barcode and send an Enter key.
5. StockScan submits the lookup.

You can also type a barcode manually and press **Enter** or click **Search**.

## Sample barcodes

Use these examples to try the lookup flow. Product availability and the returned fields depend on the current Open Food Facts record.

| Product | Barcode | Notes |
|---|---:|---|
| Nutella Hazelnut Spread, 400 g | `3017620422003` | Confirmed working during development |
| Red Bull Energy Drink, 250 ml | `9002490100070` | Example barcode; availability may vary by product record and market |

A barcode can identify a product even when the database has limited information for it. If a sample does not return a result, try another package size or barcode variant.

## API endpoints

StockScan exposes the following local endpoints:

| Method | Endpoint | Description |
|---|---|---|
| `GET` | `/` | Renders the main lookup page |
| `POST` | `/api/search` | Looks up a barcode through Open Food Facts |
| `GET` | `/api/prices/<barcode>` | Returns available UK GBP price observations for a barcode |\n| `GET` | `/api/history` | Returns recent local searches |
| `DELETE` | `/api/history/clear` | Clears local search history |

### Example request

`POST /api/search`

```json
{
  "barcode": "3017620422003"
}
```

A successful response contains a `product` object with the fields available from the external product record. A barcode that is not present in Open Food Facts returns a not-found response.

## Local search history

On first launch, StockScan creates the following file automatically:

```text
instance/stockscan.db
```

This SQLite database stores lookup history, not product catalogue data.

- The database is created automatically.
- Recent searches remain after restarting StockScan.
- Use **Clear history** to remove saved lookup history.
- Delete `instance/stockscan.db` to remove the history manually.
- The `instance` directory and database are excluded from Git.

## Project structure

```text
StockScan/
├── app/
│   ├── __init__.py
│   ├── database.py
│   ├── openfoodfacts.py
│   ├── routes.py
│   ├── templates/
│   │   ├── base.html
│   │   └── dashboard.html
│   └── static/
│       ├── css/
│       │   └── style.css
│       └── js/
│           └── app.js
├── instance/                 # Created at runtime; local SQLite history
├── .gitignore
├── README.md
├── requirements.txt
└── run.py
```

## Data source, pricing and limitations

### Product information

StockScan uses the Open Food Facts API for product information:

- Website: https://world.openfoodfacts.org/
- API documentation: https://openfoodfacts.github.io/documentation/

Open Food Facts is a community-maintained product database. Product names, brands, quantities, categories and images may be incomplete, outdated or unavailable for some barcodes. StockScan displays the fields it receives; it cannot guarantee that every barcode will be found.

Please follow the Open Food Facts API usage guidance and identify your application appropriately in API requests.

### Why product prices are not shown

Open Food Facts is primarily a product information database, not a live UK supermarket pricing feed. A product record may contain product details without containing a current retail price.

A UK price is also not a single universal value. It can vary by:
- Retailer and branch.
- Online versus in-store availability.
- Date and promotional period.
- Loyalty schemes such as Clubcard or Nectar.
- Pack size and product variant.

### Possible future price integration

There are two sensible routes to investigate:

1. **Open Prices:** Open Food Facts maintains a separate crowdsourced price project. It has a public API and may contain submitted prices, including prices from different countries. Coverage is not guaranteed for a particular UK retailer, barcode or date.  
   - Website: https://prices.openfoodfacts.org/
   - API documentation: https://prices.openfoodfacts.org/api/docs

2. **A UK supermarket price provider:** Third-party services offer retailer price search and comparison data, sometimes for Tesco, Sainsbury's, Asda and other chains. These services may require an API key or paid subscription. Their barcode matching, retailer coverage, terms and freshness should be checked before choosing one.

For a reliable implementation, price results should be shown separately from product facts and should include the retailer, currency, price date and offer/loyalty conditions where available. StockScan should never invent a price or present an old price as a live one.

## Troubleshooting

### `pip install -r requirements.txt` fails

Make sure you are in the project root directory and that `requirements.txt` contains one dependency per line. Then run:

```powershell
python -m pip install -r requirements.txt
```

### PowerShell will not activate the virtual environment

Run this in the current PowerShell window:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
```

### A barcode is not found

- Check that the barcode was entered correctly.
- Try scanning again or enter the digits manually.
- Confirm that the product exists in Open Food Facts.
- Some regional variants and pack sizes have different barcodes.

### Product information or image is missing

The source record may not contain that field or image. This is a limitation of the external data, not necessarily a problem with the lookup interface.

### Open Food Facts is unavailable

Check your internet connection and try again later. StockScan depends on the external API for product lookups.

### Port 5000 is already in use

Another application may be using port 5000. Stop that application or change the port in `run.py`.

## Development notes

- Keep product API integration in `app/openfoodfacts.py`.
- Keep price-observation integration in `app/openprices.py`.
- Keep Flask routes in `app/routes.py`.
- Keep SQLite history logic in `app/database.py`.
- Do not commit `.venv`, `instance/stockscan.db`, local secrets or machine-specific files.
- When adding another external data provider, keep its integration separate from the Open Food Facts client.

## Acknowledgements

- [Open Food Facts](https://world.openfoodfacts.org/) for its open product database and API.
- [Open Prices](https://prices.openfoodfacts.org/) for crowdsourced price observations.
- Flask for the lightweight Python web framework.
- The Python community for the libraries used in this project.

---

**StockScan** · Barcode product lookup · Flask + Open Food Facts
