# CogniStream – Data Specification Document

**Project:** Developer Flow-State & Cognitive Load Analytics  
**Version:** 1.0  
**Purpose:** Define the structure, sources, and processing rules for developer activity data.

---

## 1. Project Objective

CogniStream analyzes developer activity metadata to identify:

- Estimated uninterrupted coding sessions.
- Context switching between development activities.
- Work interruptions.
- Estimated recovery time after interruptions.
- Developer activity trends.

The system estimates work patterns using activity metadata. It does not directly measure psychological or cognitive states.

## 2. Data Sources

| Source | Events | Purpose |
|---|---|---|
| GitHub | Commit, pull request | Development activity |
| Slack | Message metadata, notification | Communication activity |
| Jira | Task update, task transition | Task management activity |
| VS Code | Coding activity, file open, idle | Coding activity patterns |

Data will initially be synthetic. Real integrations will use authorized APIs and permitted metadata.

## 3. Standard Event Schema

All source events will be transformed into a common structure.

| Field | Data Type | Description |
|---|---|---|
| event_id | String | Unique event identifier |
| developer_id | String | Developer identifier |
| team_id | String | Team identifier |
| project_id | String | Project identifier |
| event_timestamp | Datetime | Time when event occurred |
| source | String | GitHub, Slack, Jira, VS Code |
| event_type | String | Type of activity |
| session_id | String / Nullable | Associated activity session |
| environment | String | mock or production |

## 4. Event Categories

### GitHub
- commit
- pull_request

### Slack
- message_metadata
- notification

### Jira
- task_update
- task_transition

### VS Code
- coding
- file_open
- idle

## 5. Data Processing Rules

1. Remove duplicate event IDs.
2. Handle missing required fields.
3. Convert timestamps into a consistent datetime format.
4. Validate supported event sources and event types.
5. Sort events chronologically.
6. Preserve the source and environment of every event.
7. Store cleaned data in Parquet format initially.

## 6. Analytics Definitions

### Focus Session
A sequence of observed coding activity with no qualifying interruption during the defined session window.

### Context Switching
A transition between distinct activity categories or tools within a defined observation window.

### Interruption
An observed non-coding event that meets the project's interruption rules.

### Recovery Time
The estimated time between a qualifying interruption and the next observed coding activity.

### Flow Session
A candidate uninterrupted coding session lasting at least 90 minutes, subject to the configured activity-gap and interruption rules.

These are operational estimates, not direct measurements of attention or productivity.

## 7. Privacy and Data Handling

- Use synthetic data during initial development.
- Use authorized API access for real integrations.
- Do not collect keystrokes or private message content.
- Avoid collecting personal files or unrelated device activity.
- Keep mock and production environments separate.

## 8. Planned Technology Stack

| Layer | Technology |
|---|---|
| Data extraction | Python |
| Data processing | Polars |
| Orchestration | Apache Airflow |
| Database | ClickHouse |
| Backend | FastAPI |
| Frontend | React + Tremor |

## 9. Development Phases

1. Data specification and schema design.
2. Realistic synthetic dataset generation.
3. Data cleaning and validation.
4. Analytics engine development.
5. ClickHouse integration.
6. FastAPI development.
7. React dashboard development.
8. Pipeline orchestration and final integration.

---

**Document Status:** Initial specification – subject to refinement during development.