
import polars as pl
from pathlib import Path

# Project paths
PROJECT_ROOT = Path(__file__).resolve().parents[2]
INPUT_FILE = PROJECT_ROOT / "mock_data" / "cleaned_events.parquet"

OUTPUT_DETAILS = PROJECT_ROOT / "mock_data" / "interruption_episodes.csv"
OUTPUT_SUMMARY = PROJECT_ROOT / "mock_data" / "interruption_summary.csv"

# Configuration
INTERRUPTION_TYPES = [
    "notification",
    "message_metadata",
    "task_transition"
]

# Events within this gap are grouped into one episode
EPISODE_GAP_MINUTES = 10

print("\n========== COGNISTREAM INTERRUPTION EPISODE ANALYSIS ==========")

# Load cleaned events
df = pl.read_parquet(INPUT_FILE)

# Select potential interruption events
interruptions = (
    df.filter(pl.col("event_type").is_in(INTERRUPTION_TYPES))
    .sort(["developer_id", "event_timestamp"])
)

episodes_data = []

# Process each developer independently
for developer_id in interruptions["developer_id"].unique().to_list():

    developer_events = (
        interruptions
        .filter(pl.col("developer_id") == developer_id)
        .sort("event_timestamp")
        .to_dicts()
    )

    if not developer_events:
        continue

    current_episode = [developer_events[0]]

    # Group events occurring close together
    for event in developer_events[1:]:

        previous_event = current_episode[-1]

        gap_minutes = (
            event["event_timestamp"] - previous_event["event_timestamp"]
        ).total_seconds() / 60

        if gap_minutes <= EPISODE_GAP_MINUTES:
            current_episode.append(event)

        else:
            episodes_data.append(current_episode)
            current_episode = [event]

    episodes_data.append(current_episode)


# Build episode-level records
results = []

for index, episode in enumerate(episodes_data, start=1):

    developer_id = episode[0]["developer_id"]

    episode_start = episode[0]["event_timestamp"]
    episode_end = episode[-1]["event_timestamp"]

    # Find first coding event after episode starts
    next_coding = (
        df.filter(
            (pl.col("developer_id") == developer_id)
            & (pl.col("event_type") == "coding")
            & (pl.col("event_timestamp") > episode_start)
        )
        .sort("event_timestamp")
    )

    coding_resume = (
        next_coding["event_timestamp"][0]
        if next_coding.height > 0
        else None
    )

    recovery_minutes = (
        (coding_resume - episode_start).total_seconds() / 60
        if coding_resume is not None
        else None
    )

    results.append({
        "episode_id": f"INT{index:04d}",
        "developer_id": developer_id,
        "episode_start": episode_start,
        "episode_end": episode_end,
        "event_count": len(episode),
        "event_types": ", ".join(
            sorted(set(event["event_type"] for event in episode))
        ),
        "coding_resume_timestamp": coding_resume,
        "recovery_minutes": recovery_minutes
    })


# Convert results to Polars DataFrame
if results:
    episodes_df = pl.DataFrame(results).sort(
        ["developer_id", "episode_start"]
    )
else:
    episodes_df = pl.DataFrame()

# Developer-level summary
if episodes_df.height > 0:

    summary = (
        episodes_df
        .group_by("developer_id")
        .agg([
            pl.len().alias("total_episodes"),
            pl.col("event_count").sum().alias("total_events"),
            pl.col("recovery_minutes").mean().alias(
                "average_recovery_minutes"
            ),
            pl.col("recovery_minutes").max().alias(
                "maximum_recovery_minutes"
            )
        ])
        .sort("developer_id")
    )

else:
    summary = pl.DataFrame()

# Save results
episodes_df.write_csv(OUTPUT_DETAILS)
summary.write_csv(OUTPUT_SUMMARY)

# Display results
print("\n1. INTERRUPTION EPISODES")
print(episodes_df)

print("\n2. DEVELOPER INTERRUPTION SUMMARY")
print(summary)

print("\n3. OUTPUT FILES")
print("Episode details:", OUTPUT_DETAILS)
print("Summary:", OUTPUT_SUMMARY)

print("\n========== INTERRUPTION ANALYSIS COMPLETED ==========")
