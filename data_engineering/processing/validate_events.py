
import polars as pl
from pathlib import Path

# Project paths
PROJECT_ROOT = Path(__file__).resolve().parents[2]
INPUT_FILE = PROJECT_ROOT / "mock_data" / "cleaned_events.parquet"

# Read cleaned data
df = pl.read_parquet(INPUT_FILE)

print("\n========== COGNISTREAM DATA QUALITY REPORT ==========")

# 1. Total records and developers
print("\n1. BASIC INFORMATION")
print("Total records:", df.height)
print("Unique developers:", df["developer_id"].n_unique())
print("Unique projects:", df["project_id"].n_unique())

# 2. Required columns
print("\n2. SCHEMA VALIDATION")

required_columns = [
    "event_id", "developer_id", "team_id", "project_id",
    "event_timestamp", "source", "event_type",
    "session_id", "duration_seconds", "environment"
]

missing_columns = [
    col for col in required_columns if col not in df.columns
]

if missing_columns:
    print("Missing columns:", missing_columns)
else:
    print("All required columns are present.")

# 3. Duplicate event IDs
print("\n3. DUPLICATE VALIDATION")

duplicates = df.select(
    pl.col("event_id").is_duplicated().sum()
).item()

print("Duplicate event IDs:", duplicates)

# 4. Missing values
print("\n4. NULL VALUE VALIDATION")

print(df.null_count())

# 5. Invalid duration values
print("\n5. DURATION VALIDATION")

invalid_durations = df.filter(
    pl.col("duration_seconds").is_null()
    | (pl.col("duration_seconds") < 0)
).height

print("Invalid duration records:", invalid_durations)

# 6. Event distribution by source
print("\n6. EVENTS BY SOURCE")

print(
    df.group_by("source")
    .len()
    .sort("len", descending=True)
)

# 7. Event distribution by type
print("\n7. EVENTS BY TYPE")

print(
    df.group_by("event_type")
    .len()
    .sort("len", descending=True)
)

# 8. Environment validation
print("\n8. ENVIRONMENT VALIDATION")

print(
    df.group_by("environment")
    .len()
)

# 9. Timestamp validation
print("\n9. TIMESTAMP VALIDATION")

invalid_timestamps = df.filter(
    pl.col("event_timestamp").is_null()
).height

print("Invalid timestamps:", invalid_timestamps)

if df.height > 0:
    print("Earliest event:", df["event_timestamp"].min())
    print("Latest event:", df["event_timestamp"].max())

# 10. Final validation status
print("\n========== FINAL VALIDATION ==========")

checks_passed = (
    len(missing_columns) == 0
    and duplicates == 0
    and invalid_durations == 0
    and invalid_timestamps == 0
    and df.height > 0
)

if checks_passed:
    print("SUCCESS: Basic data quality checks passed!")
else:
    print("WARNING: Data quality issues detected. Review the report.")

print("\n========== VALIDATION COMPLETED ==========")
