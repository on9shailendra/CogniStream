
import polars as pl
from pathlib import Path

# -----------------------------------------
# 1. FILE CONFIGURATION
# -----------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parents[2]

INPUT_FILE = PROJECT_ROOT / "mock_data" / "developer_events.csv"
OUTPUT_FILE = PROJECT_ROOT / "mock_data" / "cleaned_events.parquet"

# -----------------------------------------
# 2. READ RAW DATA
# -----------------------------------------

df = pl.read_csv(INPUT_FILE)

print("\n========== RAW DATA ==========")
print("Total Records:", df.height)
print("Schema:", df.schema)

# -----------------------------------------
# 3. REQUIRED COLUMN VALIDATION
# -----------------------------------------

required_columns = [
    "event_id",
    "developer_id",
    "team_id",
    "project_id",
    "event_timestamp",
    "source",
    "event_type",
    "session_id",
    "duration_seconds",
    "environment"
]

missing_columns = [
    col for col in required_columns
    if col not in df.columns
]

if missing_columns:
    raise ValueError(
        f"Missing required columns: {missing_columns}"
    )

# -----------------------------------------
# 4. REMOVE DUPLICATE EVENTS
# -----------------------------------------

before = df.height

df = df.unique(
    subset=["event_id"],
    maintain_order=True
)

print("\nDuplicates Removed:", before - df.height)

# -----------------------------------------
# 5. HANDLE DATA TYPES
# -----------------------------------------

df = df.with_columns([
    pl.col("event_timestamp")
    .str.to_datetime(strict=False),

    pl.col("duration_seconds")
    .cast(pl.Int64, strict=False)
])

# -----------------------------------------
# 6. REMOVE INVALID REQUIRED RECORDS
# -----------------------------------------

df = df.drop_nulls(
    subset=[
        "event_id",
        "developer_id",
        "team_id",
        "project_id",
        "event_timestamp",
        "source",
        "event_type",
        "environment"
    ]
)

# Invalid or negative durations are not accepted
df = df.filter(
    pl.col("duration_seconds").is_not_null()
    & (pl.col("duration_seconds") >= 0)
)

# -----------------------------------------
# 7. STANDARDIZE TEXT FIELDS
# -----------------------------------------

df = df.with_columns([
    pl.col("source").str.strip_chars(),
    pl.col("event_type").str.strip_chars(),
    pl.col("environment").str.strip_chars()
])

# -----------------------------------------
# 8. SORT CHRONOLOGICALLY
# -----------------------------------------

df = df.sort(
    ["developer_id", "event_timestamp", "event_id"]
)

# -----------------------------------------
# 9. SAVE CLEANED PARQUET DATA
# -----------------------------------------

df.write_parquet(OUTPUT_FILE)

# -----------------------------------------
# 10. FINAL REPORT
# -----------------------------------------

print("\n========== CLEANING REPORT ==========")

print("Clean Records:", df.height)
print("Unique Developers:", df["developer_id"].n_unique())

print("\nEvent Distribution:")
print(
    df.group_by("event_type")
    .len()
    .sort("event_type")
)

print("\nEnvironment Distribution:")
print(
    df.group_by("environment").len()
)

print("\nFinal Schema:")
print(df.schema)

print("\nOutput File:", OUTPUT_FILE)

print("\nDATA CLEANING COMPLETED SUCCESSFULLY!")
