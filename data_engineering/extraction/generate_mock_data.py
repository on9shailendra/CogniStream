
import pandas as pd
from datetime import datetime, timedelta
from pathlib import Path

# -----------------------------------------
# 1. PROJECT CONFIGURATION
# -----------------------------------------

OUTPUT_DIR = Path(__file__).resolve().parents[2] / "mock_data"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

OUTPUT_FILE = OUTPUT_DIR / "developer_events.csv"

DEVELOPERS = ["DEV001", "DEV002", "DEV003"]

TEAM_ID = "TEAM001"
PROJECT_ID = "COGNISTREAM"

EVENTS = []


# -----------------------------------------
# 2. EVENT CREATION FUNCTION
# -----------------------------------------

def add_event(
    developer_id,
    timestamp,
    source,
    event_type,
    session_id="NO_SESSION",
    duration_seconds=0
):
    EVENTS.append({
        "developer_id": developer_id,
        "team_id": TEAM_ID,
        "project_id": PROJECT_ID,
        "event_timestamp": timestamp,
        "source": source,
        "event_type": event_type,
        "session_id": session_id,
        "duration_seconds": duration_seconds,
        "environment": "mock"
    })


# -----------------------------------------
# 3. GENERATE CODING SESSION
# -----------------------------------------

def generate_coding_session(
    developer_id,
    start_time,
    duration_minutes,
    session_id
):
    # Record file opening
    add_event(
        developer_id,
        start_time,
        "VS Code",
        "file_open",
        session_id
    )

    # Generate coding activity every 5 minutes
    for minute in range(0, duration_minutes, 5):

        event_time = start_time + timedelta(minutes=minute)

        add_event(
            developer_id,
            event_time,
            "VS Code",
            "coding",
            session_id,
            duration_seconds=300
        )


# -----------------------------------------
# 4. GENERATE DEVELOPER ACTIVITY
# -----------------------------------------

work_date = (datetime.now() - timedelta(days=1)).date()

for index, developer in enumerate(DEVELOPERS):

    # Different starting time for each developer
    start_time = datetime.combine(
        work_date,
        datetime.min.time()
    ) + timedelta(hours=9, minutes=index * 10)

    # First coding session: 100 minutes
    session_1 = f"{developer}_SESSION_01"

    generate_coding_session(
        developer,
        start_time,
        100,
        session_1
    )

    # Potential interruption: Slack notification
    interruption_time = start_time + timedelta(minutes=100)

    add_event(
        developer,
        interruption_time,
        "Slack",
        "notification"
    )

    # Communication metadata
    add_event(
        developer,
        interruption_time + timedelta(minutes=2),
        "Slack",
        "message_metadata"
    )

    # GitHub commit
    add_event(
        developer,
        interruption_time + timedelta(minutes=4),
        "GitHub",
        "commit"
    )

    # Jira task transition
    add_event(
        developer,
        interruption_time + timedelta(minutes=6),
        "Jira",
        "task_transition"
    )

    # Second coding session resumes after 15 minutes
    session_2_start = interruption_time + timedelta(minutes=15)

    session_2 = f"{developer}_SESSION_02"

    generate_coding_session(
        developer,
        session_2_start,
        95,
        session_2
    )

    # GitHub pull request
    add_event(
        developer,
        session_2_start + timedelta(minutes=95),
        "GitHub",
        "pull_request"
    )


# -----------------------------------------
# 5. SORT AND ASSIGN EVENT IDS
# -----------------------------------------

EVENTS.sort(key=lambda event: (
    event["developer_id"],
    event["event_timestamp"]
))

for index, event in enumerate(EVENTS, start=1):
    event["event_id"] = f"EVT{index:04d}"


# -----------------------------------------
# 6. CREATE DATAFRAME AND SAVE CSV
# -----------------------------------------

df = pd.DataFrame(EVENTS)

df.to_csv(OUTPUT_FILE, index=False)

print("\n========== COGNISTREAM MOCK DATA ==========")
print("Total Events:", len(df))
print("Developers:", df["developer_id"].nunique())
print("Sources:", df["source"].unique())
print("\nEvent Distribution:")
print(df["event_type"].value_counts())
print("\nOutput File:", OUTPUT_FILE)
print("\n========== DATA GENERATION COMPLETED ==========")
