
import polars as pl
from pathlib import Path

# Project paths
PROJECT_ROOT = Path(__file__).resolve().parents[2]
INPUT_FILE = PROJECT_ROOT / "mock_data" / "cleaned_events.parquet"

# Load cleaned data
df = pl.read_parquet(INPUT_FILE)

print("\n========== COGNISTREAM FOCUS SESSION ANALYSIS ==========")

# Keep only coding events
coding_df = df.filter(
    pl.col("event_type") == "coding"
)

# Group coding events by developer and session
sessions = (
    coding_df
    .group_by(["developer_id", "session_id"])
    .agg([
        pl.col("event_timestamp").min().alias("session_start"),
        (
            pl.col("event_timestamp").max()
            + pl.duration(seconds=300)
        ).alias("session_end"),
        pl.col("duration_seconds").sum().alias("coding_duration_seconds"),
        pl.len().alias("coding_event_count")
    ])
    .with_columns([
        (
            pl.col("session_end") - pl.col("session_start")
        ).dt.total_minutes().alias("session_span_minutes"),

        (
            pl.col("coding_duration_seconds") / 60
        ).alias("coding_duration_minutes")
    ])
    .sort(["developer_id", "session_start"])
)

# Identify sessions lasting 90 minutes or more
sessions = sessions.with_columns(
    (
        pl.col("session_span_minutes") >= 90
    ).alias("long_session_90_plus")
)

# Display session details
print("\n1. SESSION DETAILS")
print(sessions)

# Developer-level summary
summary = (
    sessions
    .group_by("developer_id")
    .agg([
        pl.len().alias("total_sessions"),
        pl.col("coding_duration_minutes").sum().alias("total_coding_minutes"),
        pl.col("coding_duration_minutes").mean().alias("average_coding_minutes"),
        pl.col("session_span_minutes").max().alias("longest_session_minutes"),
        pl.col("long_session_90_plus").sum().alias("sessions_90_plus")
    ])
    .sort("developer_id")
)

print("\n2. DEVELOPER FOCUS SUMMARY")
print(summary)

# Save analytical outputs
OUTPUT_FILE = PROJECT_ROOT / "mock_data" / "focus_sessions.parquet"
SUMMARY_FILE = PROJECT_ROOT / "mock_data" / "focus_summary.csv"

sessions.write_parquet(OUTPUT_FILE)
summary.write_csv(SUMMARY_FILE)

print("\n3. OUTPUT FILES")
print("Session details:", OUTPUT_FILE)
print("Developer summary:", SUMMARY_FILE)

print("\n========== ANALYSIS COMPLETED ==========")
