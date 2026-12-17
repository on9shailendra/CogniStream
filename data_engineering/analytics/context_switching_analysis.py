
import polars as pl
from pathlib import Path

# Project paths
PROJECT_ROOT = Path(__file__).resolve().parents[2]

INPUT_FILE = PROJECT_ROOT / "mock_data" / "cleaned_events.parquet"
TRANSITION_FILE = PROJECT_ROOT / "mock_data" / "context_transitions.csv"
SUMMARY_FILE = PROJECT_ROOT / "mock_data" / "context_switching_summary.csv"

# Load cleaned data
df = pl.read_parquet(INPUT_FILE)

print("\n========== COGNISTREAM CONTEXT SWITCHING ANALYSIS ==========")

# Sort events chronologically for each developer
df = df.sort(["developer_id", "event_timestamp", "event_id"])

# Get previous application for each developer
df = df.with_columns(
    pl.col("source")
    .shift(1)
    .over("developer_id")
    .alias("previous_source")
)

# Keep only actual application changes
transitions = df.filter(
    pl.col("previous_source").is_not_null()
    & (pl.col("source") != pl.col("previous_source"))
)

# Create transition labels
transitions = transitions.with_columns(
    pl.concat_str([
        pl.col("previous_source"),
        pl.lit(" -> "),
        pl.col("source")
    ]).alias("transition")
)

# Display transition details
print("\n1. APPLICATION TRANSITIONS")
print(
    transitions.select([
        "developer_id",
        "event_timestamp",
        "previous_source",
        "source",
        "transition"
    ])
)

# Count transitions by application pair
transition_summary = (
    transitions
    .group_by(["previous_source", "source"])
    .len()
    .sort("len", descending=True)
)

print("\n2. MOST FREQUENT APPLICATION TRANSITIONS")
print(transition_summary)

# Count transitions for each developer
developer_summary = (
    transitions
    .group_by("developer_id")
    .len()
    .rename({"len": "total_context_switches"})
    .sort("developer_id")
)

print("\n3. DEVELOPER-WISE CONTEXT SWITCHING")
print(developer_summary)

# Save outputs
transitions.write_csv(TRANSITION_FILE)
developer_summary.write_csv(SUMMARY_FILE)

print("\n4. OUTPUT FILES")
print("Transition details:", TRANSITION_FILE)
print("Developer summary:", SUMMARY_FILE)

print("\n========== ANALYSIS COMPLETED ==========")
