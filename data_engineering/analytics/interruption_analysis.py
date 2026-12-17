
import polars as pl
from pathlib import Path

# Project paths
PROJECT_ROOT = Path(__file__).resolve().parents[2]

INPUT_FILE = PROJECT_ROOT / "mock_data" / "cleaned_events.parquet"
OUTPUT_FILE = PROJECT_ROOT / "mock_data" / "interruption_analysis.csv"

# Load data
df = pl.read_parquet(INPUT_FILE)

print("\n========== COGNISTREAM INTERRUPTION ANALYSIS ==========")

# Sort events by developer and timestamp
df = df.sort(["developer_id", "event_timestamp"])

# Identify potential interruption events
interruption_types = [
    "notification",
    "message_metadata",
    "task_transition"
]

interruptions = df.filter(
    pl.col("event_type").is_in(interruption_types)
)

# Find the next coding event for each developer
coding_events = (
    df.filter(pl.col("event_type") == "coding")
    .select([
        "developer_id",
        pl.col("event_timestamp").alias("next_coding_timestamp")
    ])
)

results = []

for event in interruptions.iter_rows(named=True):

    developer = event["developer_id"]
    interruption_time = event["event_timestamp"]

    next_coding = (
        coding_events
        .filter(
            (pl.col("developer_id") == developer)
            & (pl.col("next_coding_timestamp") > interruption_time)
        )
        .sort("next_coding_timestamp")
        .head(1)
    )

    if next_coding.height > 0:

        resume_time = next_coding["next_coding_timestamp"][0]

        recovery_minutes = (
            resume_time - interruption_time
        ).total_seconds() / 60

        results.append({
            "developer_id": developer,
            "interruption_type": event["event_type"],
            "interruption_timestamp": interruption_time,
            "coding_resume_timestamp": resume_time,
            "recovery_minutes": recovery_minutes
        })

# Convert results into a DataFrame
if results:
    result_df = pl.DataFrame(results)

    print("\n1. POTENTIAL INTERRUPTION DETAILS")
    print(result_df)

    # Developer-level summary
    summary = (
        result_df
        .group_by("developer_id")
        .agg([
            pl.len().alias("potential_interruptions"),
            pl.col("recovery_minutes").mean().alias("average_recovery_minutes"),
            pl.col("recovery_minutes").max().alias("maximum_recovery_minutes")
        ])
        .sort("developer_id")
    )

    print("\n2. DEVELOPER RECOVERY SUMMARY")
    print(summary)

    # Save results
    result_df.write_csv(OUTPUT_FILE)

    print("\nOutput file:", OUTPUT_FILE)

else:
    print("No potential interruption events found.")

print("\n========== ANALYSIS COMPLETED ==========")
