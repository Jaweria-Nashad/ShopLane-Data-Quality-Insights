# Step-by-step: complete and run the ShopLane project

## What you need
- A computer with Python 3.10 or newer
- The `shoplane_project` folder extracted from the ZIP
- Internet only for installing the Python packages (not for running the project)

## Step 1 — Extract the ZIP
1. Download `ShopLane_Data_Quality_Insights_Project.zip`.
2. Right-click it and choose **Extract All**.
3. Open the extracted `shoplane_project` folder.

## Step 2 — Open the project folder
1. Open VS Code (or another Python editor).
2. Choose **File → Open Folder**.
3. Select the extracted `shoplane_project` folder.
4. Check that you can see `pipeline.py`, `analysis.py`, `app.py`, `data`, `outputs` and `notebooks`.

## Step 3 — Open a terminal in that folder
In VS Code choose **Terminal → New Terminal**. Make sure the terminal is inside the `shoplane_project` folder.

## Step 4 — Create an environment (recommended)
Run:

```bash
python -m venv .venv
```

Activate it on Windows:

```bash
.venv\\Scripts\\activate
```

If PowerShell blocks activation, use Command Prompt or continue with your normal Python environment.

## Step 5 — Install the required libraries
Run:

```bash
pip install -r requirements.txt
```

Wait for installation to finish.

## Step 6 — Run the cleaning pipeline
Run:

```bash
python pipeline.py
```

Expected result: a message that 4,962 clean rows were saved and validation passed.

Open these files to see the result:
- `data/raw/orders_raw.csv` — original raw file, preserved
- `data/clean/orders_clean.csv` — cleaned file
- `outputs/cleaning_log.csv` — each cleaning rule and its effect
- `outputs/quality_report.md` — quality summary and validation

## Step 7 — Run the analysis
Run:

```bash
python analysis.py
```

It creates summary tables, evidence-based findings and four PNG charts inside `outputs`.

Open the PNG files to view the charts. Read `outputs/findings.txt` for the four findings calculated from this dataset.

## Step 8 — Open the notebook (optional, useful for learning)
Run:

```bash
jupyter notebook
```

A browser tab opens. Open `notebooks/ShopLane_Project.ipynb`. Run cells from top to bottom using **Run → Run All Cells**. The notebook demonstrates profiling, cleaning, validation, analysis and charts.

## Step 9 — Launch the interactive dashboard
Run:

```bash
streamlit run app.py
```

A browser page opens. Use the sidebar to filter by city and category. The metrics and charts update based on your filters.

## Step 10 — What to submit
Submit the whole `shoplane_project` folder (or ZIP), making sure it includes:
- untouched raw CSV
- cleaned CSV
- pipeline and analysis code
- cleaning log and quality report
- at least three charts (this project includes four)
- at least three evidence-based findings (this project includes four)
- Streamlit dashboard code
- README and requirements file

## Important
Do not edit or overwrite `data/raw/orders_raw.csv`. If you want to repeat the work, run `python pipeline.py` again. The pipeline recreates the clean output from the raw file.
