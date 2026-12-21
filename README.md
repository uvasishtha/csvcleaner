# CSV Clinic 

**Interactive Data Quality & Cleaning Tool**

A free, browser-based data quality application. Upload a CSV and instantly receive a comprehensive report identifying missing values, duplicate records, outliers, inconsistent data types, and other data quality issues. Then selectively clean your dataset, preview the changes, and download the results.

> Find the problems in your data before they become problems in your analysis.

**Live demo:** https://csvcleanergit-fwvnvdeqxzpwgpbjygsvx2.streamlit.app/

## Product principle

No login, no signup, no API keys, no database, and no paid services. Anyone can open the application and use it immediately. All processing happens in memory in your browser session — nothing is saved to a server and nothing is sent to external services.

## Features

- **Drag-and-drop CSV upload** with graceful handling of encoding issues and malformed files
- **Dataset overview**: total rows/columns, missing values, duplicate rows, complete rows, memory usage, and a preview of the first 10 rows
- **Missing value analysis**: per-column missing counts and percentages, sortable table, bar chart, and high-missingness column identification
- **Duplicate detection**: duplicate row counts/percentages, preview of duplicated rows, and optional removal
- **Outlier detection**: IQR-based outlier detection for numeric columns with bounds, counts, percentages, and interactive box plots
- **Data type analysis**: detected types per column, mixed/inconsistent value flags, and suggested conversions (numeric/datetime)
- **Column statistics**: mean, median, std, min, max, quartiles (numeric); unique values, mode, frequency (categorical)
- **Interactive cleaning panel**: choose which operations to apply, preview their impact before applying, and review a history of applied operations
- **Visualizations**: missing-value bar charts, box plots, histograms, categorical distributions, and before/after comparisons
- **Export**: download the cleaned dataset as CSV, the full quality report as JSON, and a quality summary as CSV

## Screenshots

> Screenshots of the landing page, analysis dashboard, cleaning panel, and export section go here.
>
> - Landing page with branding and upload area
> - Dataset overview with metric cards
> - Missing values and outlier visualizations
> - Cleaning panel with operation selection and preview
> - Export downloads

## Technology stack

- **Python 3.11+**
- **Streamlit** — web UI
- **pandas** — data manipulation
- **NumPy** — numerical operations
- **Plotly** — interactive visualizations

## Architecture

The code is organized into reusable modules under `src/`:

```text
csv-clinic/
├── app.py                 # Streamlit application (UI + workflow)
├── requirements.txt       # Python dependencies
├── README.md
├── .gitignore
├── src/
│   ├── __init__.py
│   ├── data_loader.py     # CSV loading & missing-value token handling
│   ├── profiler.py        # Dataset overview & column statistics
│   ├── missing_values.py  # Missing-value analysis
│   ├── duplicate_detection.py  # Duplicate row detection & removal
│   ├── outlier_detection.py    # IQR outlier detection
│   ├── type_detection.py       # Data type analysis
│   ├── cleaning.py            # Cleaning session & operations
│   ├── visualizations.py      # Plotly charts
│   └── export.py              # CSV/JSON report generation
├── tests/
│   ├── test_profiler.py
│   ├── test_missing_values.py
│   ├── test_duplicates.py
│   ├── test_outliers.py
│   ├── test_cleaning.py
│   └── test_export.py
└── sample_data/
    └── sample_sales.csv   # Sample dataset with data quality issues
```

Key design decisions:
- The original uploaded dataset is never modified; all cleaning happens on a separate working copy.
- Cleaning operations are opt-in — nothing is applied automatically.
- Each operation previews its impact before being applied.
- A `CleaningSession` tracks the working dataframe and a history of applied operations.
- Exports include original/final dimensions, missing-value stats, duplicate counts, outlier counts, type info, and cleaning operations applied.

## Local setup

### 1. Clone the repository

```bash
git clone https://github.com/uvasishtha/csvcleaner.git
cd csvcleaner
```

### 2. Create a virtual environment and install dependencies

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### 3. Run the application

```bash
streamlit run app.py
```

Then open the URL shown in your terminal (typically `http://localhost:8501`).

## Example usage

1. Run `streamlit run app.py`.
2. Upload a CSV file (try `sample_data/sample_sales.csv` which contains missing values, an outlier, and a bad date).
3. Review the **Dataset Overview** metrics and preview.
4. Switch to **Quality Analysis** to explore missing values, duplicates, outliers, and data types.
5. Go to **Cleaning**, select the operations you want, preview their impact, and apply them.
6. Visit **Export** to download the cleaned CSV, the JSON quality report, and the CSV summary.

## Testing

The project uses `pytest`. Run the full test suite from the repository root:

```bash
source .venv/bin/activate
pytest
```

Tests cover missing-value calculations, duplicate detection, IQR outlier detection, data type detection, every cleaning operation, original-dataset preservation, export functionality, and edge cases.

## Deployment (Streamlit Community Cloud)

CSV Clinic is ready to deploy on [Streamlit Community Cloud](https://streamlit.io/cloud):

1. Push this repository to GitHub.
2. Go to [share.streamlit.io](https://share.streamlit.io) and connect your GitHub account.
3. Click "Create a new app", select your `csvcleaner` repository.
4. Set the main file path to `app.py`.
5. Click "Deploy".

The app builds using `requirements.txt` and is available at a public Streamlit URL. No server, database, or API key is needed.

## Data quality & edge cases handled

- Empty CSV files, missing/malformed headers, entirely empty columns
- Single-column datasets, datasets with no numeric or no categorical columns
- Missing values encoded as `NA`, `N/A`, `null`, `None`, `nan`, `-`, etc.
- Invalid numeric and datetime conversions (coerced gracefully to missing)
- Unicode characters and unusual column names
- Processing in memory with no persistence

## License

MIT License. Feel free to use, modify, and distribute.
- **pytest** — testing
