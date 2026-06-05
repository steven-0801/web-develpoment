# Web Development Project Portfolio

Three complete web development projects showcasing full-stack capabilities from data extraction to visualization.

## Project Overview

| Project | Tech Stack | Problem Solved | Price Range |
|---------|-----------|----------------|-------------|
| **Web1: Web Scraper** | Python + Requests + BeautifulSoup | Extract data from websites, export to CSV | $80-150 |
| **Web2: REST API** | Flask + Pandas + CORS | Provide data interface with CRUD operations | $150-300 |
| **Web3: Data Dashboard** | Streamlit + Plotly + Pandas | Interactive data visualization and analysis | $300-600 |

## Complete Data Workflow

These three projects form a **complete data solution pipeline**:

Web1 Scraper → Web2 API → Web3 Dashboard
Extract Serve Visualize


## Project Details

### Web1: Web Scraper

A configurable web scraper. Users customize target URL, CSS selectors, request delays, and output settings via `config.json` — no code changes required.

**Features**:
- Pagination support
- Random delays to avoid blocking
- CSV export
- Fully configurable (JSON)

**Quick Start**:
```bash
cd WebScraper
pip install -r requirements.txt
python scraper.py

Web2: REST API Service
Product management REST API with full CRUD operations, search, filtering, and CSV import/export.

Features:

Create, read, update, delete products

Search and filter

CSV batch import/export

Statistics endpoint

Native Chinese/UTF-8 support

Quick Start:

```bash
cd REST_API
pip install -r requirements.txt
python app.py
```

Sample Request:

```bash
curl http://localhost:5000/api/products
```

Web3: Data Dashboard
Interactive data dashboard built with real datasets (Kaggle Brazilian E-Commerce data).

Features:

Upload CSV/Excel files

Auto-generate bar charts, pie charts, trend lines

Interactive filters (date range, categories)

Data statistics and distribution analysis

Export filtered data

Quick Start:

```bash
cd DataDashboard
pip install -r requirements.txt
streamlit run dashboard.py
```

Tech Stack Summary
Category	Technologies
Web Scraping	Requests, BeautifulSoup4
Backend API	Flask, Flask-CORS
Data Processing	Pandas, NumPy
Visualization	Plotly, Streamlit
Data Formats	CSV, Excel, JSON

License
MIT
