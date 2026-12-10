from pathlib import Path

folders = [
    "page_modules",
    "src",
    "database",
    "assets",
    "exports",
    "datasets"
]

files = [
    "app.py",
    "requirements.txt",
    "README.md",

    "page_modules/dashboard.py",
    "page_modules/data_import.py",
    "page_modules/data_overview.py",
    "page_modules/data_cleaning.py",
    "page_modules/data_formatting.py",
    "page_modules/data_transformation.py",
    "page_modules/exploratory_analysis.py",
    "page_modules/visualization.py",
    "page_modules/machine_learning.py",
    "page_modules/ai_analyst.py",
    "page_modules/reports.py",
    "page_modules/settings.py",

    "src/data_loader.py",
    "src/cleaning_engine.py",
    "src/transformation_engine.py",
    "src/analysis_engine.py",
    "src/visualization_engine.py",
    "src/ml_engine.py",
    "src/ai_engine.py",

    "database/connection.py"
]

# Create folders
for folder in folders:
    Path(folder).mkdir(parents=True, exist_ok=True)

# Create files
for file in files:
    Path(file).parent.mkdir(parents=True, exist_ok=True)
    Path(file).touch(exist_ok=True)

print("InsightX project structure created successfully!")