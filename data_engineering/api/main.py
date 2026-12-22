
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
