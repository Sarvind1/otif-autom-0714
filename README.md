# OTIF Pipeline

A Python-based supply chain analytics system that calculates On-Time In-Full (OTIF) metrics and Turnaround Time (TAT) for purchase orders. Ingests data from Redshift databases, SharePoint, and Excel files, applies complex business logic transformations, and generates detailed reports.

## Features

- **Multi-source data ingestion**: Redshift (SQL queries), SharePoint Excel files, and local CSV/Excel files
- **Configurable TAT calculation**: Stage-based turnaround time computation with dependency management and fallback logic
- **Parallel processing**: Multi-threaded data fetching for improved performance
- **Data transformation pipeline**: Applies business rules for payment terms, blockers, vendor mappings, and compliance checks
- **Automated reporting**: Generates Excel and CSV outputs with stage-level analysis
- **Flexible configuration**: JSON-based stage configuration with expression evaluation for calculations

## Tech Stack

- **Python 3.7+**
- **Data Processing**: pandas, NumPy
- **Database**: Redshift (via pyodbc)
- **Spreadsheets**: openpyxl
- **Configuration**: Pydantic
- **SharePoint Integration**: Office365-REST-Python-Client
- **Other**: tqdm (progress bars), logging

## Setup

1. **Clone and create virtual environment:**
   ```bash
   git clone <repo-url>
   cd otif-pipeline
   python3 -m venv .venv
   source .venv/bin/activate  # On Windows: .venv\Scripts\activate
   ```

2. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Configure credentials:**
   Create a `creds.txt` file in the root directory with:
   ```
   REDSHIFT_HOST=<host>
   REDSHIFT_PORT=<port>
   REDSHIFT_USER=<user>
   REDSHIFT_PASSWORD=<password>
   REDSHIFT_DATABASE=<database>
   SHAREPOINT_ROOT_URL=<sharepoint-url>
   SHAREPOINT_RELATIVE_URL=<relative-path>
   ```

4. **Prepare data files:**
   - Reference mappings should be placed in `local_data_dnd/` (excels and tables subdirectories)
   - Static mappings can be placed in `static/`

## Usage

Run the main pipeline:
```bash
python app.py
```

The pipeline will:
1. Load credentials from `creds.txt`
2. Ingest tables from Redshift
3. Ingest Excel files from SharePoint
4. Calculate main dataframe with OTIF metrics
5. Calculate Day-of-Delivery (DoD) view
6. Upload results to SharePoint

Outputs are generated in the `outputs/` directory with timestamped CSV, Excel, and JSON files.

## Project Structure

- `app.py` - Main entry point with progress tracking
- `main.py` - Core data transformation logic
- `tat_calculator.py` - Turnaround time calculation engine
- `ingestion_tables_multithreading.py` - Redshift data ingestion
- `ingestion_excels.py` - SharePoint Excel ingestion
- `dod.py` - Day-of-Delivery calculations
- `local_data_dnd/` - Reference data (mappings and lookup tables)
- `outputs/` - Generated reports and logs