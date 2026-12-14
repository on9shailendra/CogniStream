
CogniStream 🚀
 Developer Flow-State & Cognitive Load Analytics Platform

📌 Project Overview

CogniStream is an end-to-end Data Engineering and Analytics platform designed to analyze developer workflows, identify productivity friction, and measure uninterrupted coding sessions.

Traditional developer productivity metrics such as lines of code, commits, and completed tickets focus primarily on output rather than the quality of the development process.

CogniStream addresses this limitation by analyzing timestamped developer activity events from multiple sources, including GitHub, Slack, Jira, and VS Code ActivityWatch.

The platform identifies potential interruptions, context switches, uninterrupted coding blocks, and estimated recovery time to help engineering teams understand and reduce workflow friction.

🎯 Project Objectives

- Analyze developer activity across multiple platforms.
- Identify interruptions and context-switching patterns.
- Calculate uninterrupted coding sessions.
- Estimate developer flow-state duration.
- Identify major sources of workflow disruption.
- Provide actionable team-level analytics through an interactive dashboard.

🏗️ System Architecture & Workflow

CogniStream follows an end-to-end data engineering pipeline:

1. **Data Ingestion:** Extract developer activity events from GitHub, Slack, Jira, and IDE activity sources using Python.
2. **Workflow Orchestration:** Use Apache Airflow to schedule, manage, and monitor automated extraction and processing tasks.
3. **Data Processing:** Use Python and Polars to clean, validate, standardize, and transform raw event data.
4. **OLAP Storage:** Store structured timestamped events in ClickHouse for efficient analytical queries.
5. **Flow-State Analytics:** Apply SQL and Python-based logic to identify uninterrupted coding blocks, context switches, interruptions, and estimated recovery time.
6. **Backend Development:** Build REST APIs using FastAPI to serve processed analytical results.
7. **Dashboard & Visualization:** Develop an interactive React dashboard using Tremor.js to visualize developer workflow analytics.
🛠️ Technology Stack

| Category | Technology |
|---|---|
| Programming | Python |
| Data Orchestration | Apache Airflow |
| Data Processing | Polars |
| OLAP Database | ClickHouse |
| Query Language | SQL |
| Backend | FastAPI |
| Frontend | React.js |
| Visualization | Tremor.js |
| Data Sources | GitHub, Slack, Jira, ActivityWatch |
| Development Tools | VS Code, Git, GitHub |

📊 Key Analytics

- Uninterrupted Flow Blocks
- Average Flow Duration
- Context-Switching Frequency
- Interruption Source Analysis
- Estimated Recovery Time
- Team-Level Workflow Insights
- Developer Activity Timeline

📅 Development Roadmap

| Timeline | Development Focus |
|---|---|
| Week 1 | API Ingestion, Python Extraction, Airflow Setup, React UI Scaffolding |
| Week 2 | ClickHouse Database, Polars Processing, Initial Dashboard Metrics |
| Week 3 | Flow-State Detection, Context-Switching Analytics, Visualization |
| Week 4 | FastAPI Integration, Frontend Connectivity, Testing and Refinement |
## 🔒 Data Privacy
The project is designed around synthetic or explicitly authorized developer activity data. It focuses on workflow analytics rather than monitoring private communications or individual employee behavior.
## 🚀 Project Status
Currently in development.
**CogniStream – Understanding Developer Workflow Beyond Traditional Productivity Metrics.**
