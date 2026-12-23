
import clickhouse_connect
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(
    title="CogniStream API",
    description="Developer Flow-State and Cognitive Load Analytics",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


def get_client():
    return clickhouse_connect.get_client(
        host="localhost",
        port=8123,
        username="admin",
        password="CogniStream_DB_2026",
        database="cognistream"
    )


@app.get("/")
def home():
    return {"message": "Welcome to CogniStream API"}


@app.get("/api/analytics/overview")
def overview():
    client = get_client()
    try:
        result = client.query("""
            SELECT
                count() AS total_events,
                uniqExact(developer_id) AS total_developers,
                countIf(event_type = 'coding') AS coding_events
            FROM developer_events
        """)
        row = result.result_rows[0]

        return {
            "total_events": row[0],
            "total_developers": row[1],
            "coding_events": row[2]
        }
    finally:
        client.close()


@app.get("/api/analytics/focus")
def focus_analytics():
    client = get_client()
    try:
        result = client.query("""
            SELECT *
            FROM focus_sessions
            ORDER BY developer_id, session_start
        """)
        return [
            dict(zip(result.column_names, row))
            for row in result.result_rows
        ]
    finally:
        client.close()


@app.get("/api/analytics/interruptions")
def interruption_analytics():
    client = get_client()
    try:
        result = client.query("""
            SELECT *
            FROM interruption_episodes
            ORDER BY developer_id, episode_start
        """)
        return [
            dict(zip(result.column_names, row))
            for row in result.result_rows
        ]
    finally:
        client.close()


@app.get("/api/analytics/context-switching")
def context_switching_analytics():
    client = get_client()
    try:
        result = client.query("""
            SELECT *
            FROM context_transitions
            ORDER BY developer_id, event_timestamp
        """)
        return [
            dict(zip(result.column_names, row))
            for row in result.result_rows
        ]
    finally:
        client.close()

@app.get("/api/analytics/developer-comparison")
def developer_comparison():
    client = get_client()

    try:
        result = client.query("""
            SELECT
                f.developer_id,
                f.total_coding_minutes,
                f.total_focus_sessions,
                f.average_focus_minutes,
                f.long_focus_sessions,
                coalesce(i.interruption_episodes, 0) AS interruption_episodes,
                coalesce(c.context_transitions, 0) AS context_transitions

            FROM
            (
                SELECT
                    developer_id,
                    sum(coding_duration_minutes) AS total_coding_minutes,
                    count() AS total_focus_sessions,
                    round(avg(coding_duration_minutes), 2) AS average_focus_minutes,
                    countIf(long_session_90_plus = 1) AS long_focus_sessions
                FROM focus_sessions
                GROUP BY developer_id
            ) AS f

            LEFT JOIN
            (
                SELECT
                    developer_id,
                    count() AS interruption_episodes
                FROM interruption_episodes
                GROUP BY developer_id
            ) AS i
            ON f.developer_id = i.developer_id

            LEFT JOIN
            (
                SELECT
                    developer_id,
                    count() AS context_transitions
                FROM context_transitions
                GROUP BY developer_id
            ) AS c
            ON f.developer_id = c.developer_id

            ORDER BY f.developer_id
        """)

        columns = result.column_names

        return [
            dict(zip(columns, row))
            for row in result.result_rows
        ]

    finally:
        client.close()
