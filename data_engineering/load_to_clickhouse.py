
import polars as pl
import clickhouse_connect
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "mock_data"

client = clickhouse_connect.get_client(
    host="localhost",
    port=8123,
    username="admin",
    password="CogniStream_DB_2026",
    database="cognistream"
)

try:
    # Read analytics datasets
    focus = pl.read_parquet(DATA_DIR / "focus_sessions.parquet")

    interruptions = pl.read_csv(
        DATA_DIR / "interruption_episodes.csv"
    )

    transitions = pl.read_csv(
        DATA_DIR / "context_transitions.csv"
    )

    # Convert timestamp strings to datetime
    interruptions = interruptions.with_columns([
        pl.col("episode_start").str.to_datetime(strict=False),
        pl.col("episode_end").str.to_datetime(strict=False),
        pl.col("coding_resume_timestamp")
        .replace("", None)
        .str.to_datetime(strict=False)
    ])

    transitions = transitions.with_columns(
        pl.col("event_timestamp").str.to_datetime(strict=False)
    )

    # Select only columns present in ClickHouse tables
    focus = focus.select([
        "developer_id",
        "session_id",
        "session_start",
        "session_end",
        "coding_event_count",
        "session_span_minutes",
        "coding_duration_minutes",
        "long_session_90_plus"
    ])

    interruptions = interruptions.select([
        "episode_id",
        "developer_id",
        "episode_start",
        "episode_end",
        "event_count",
        "event_types",
        "coding_resume_timestamp",
        "recovery_minutes"
    ])

    transitions = transitions.select([
        "developer_id",
        "event_timestamp",
        "previous_source",
        "source",
        "transition"
    ])

    # Clear old analytics records to avoid duplicates on reruns
    for table in [
        "focus_sessions",
        "interruption_episodes",
        "context_transitions"
    ]:
        client.command(f"TRUNCATE TABLE {table}")

    # Insert datasets
    client.insert(
        "focus_sessions",
        focus.rows(),
        column_names=focus.columns
    )

    client.insert(
        "interruption_episodes",
        interruptions.rows(),
        column_names=interruptions.columns
    )

    client.insert(
        "context_transitions",
        transitions.rows(),
        column_names=transitions.columns
    )

    print("Analytics data loaded successfully!")

    for table in [
        "focus_sessions",
        "interruption_episodes",
        "context_transitions"
    ]:
        count = client.query(
            f"SELECT count() FROM {table}"
        ).result_rows[0][0]

        print(f"{table}: {count} records")

finally:
    client.close()
