# Accomplish Onboarding

Accomplish Onboarding is an automated, deterministic workflow system designed to streamline the technical integration of new employees. It translates structured configuration files into a series of coordinated system actions, including cloud service provisioning, local workspace setup, and team communications.

## Overview

The system operates on a "Plan-then-Execute" model, utilizing a deterministic execution engine to ensure reliability across five distinct phases of the onboarding lifecycle. By centralizing employee data in a single configuration file, Accomplish minimizes manual overhead and eliminates configuration drift during the onboarding process.

## Core Functional Phases

### 1. Configuration Analysis
The system parses human-readable Markdown or machine-readable JSON files to extract critical employee metadata, including:
*   Identity and Role (Name, Team, Position)
*   Temporal Data (Start Date, Timezone)
*   Infrastructural requirements (GitHub repositories, Slack channels)

### 2. GitHub Infrastructure
Automates the creation of employee-specific onboarding issues within designated repositories. It performs existence checks to prevent duplicate issue creation and ensures all relevant project links are attached to the issue body.

### 3. Calendar Orchestration
Integrates with the Google Calendar API to synchronize scheduled events. The system automatically provisions:
*   Day 1 Standups
*   Manager 1:1 sessions
*   Team Welcome meetings
Timezone normalization is handled automatically based on the employee's configured region.

### 4. Workspace Provisioning
Executes local system operations to prepare the developer's physical or virtual environment:
*   **Directory Scaffolding**: Creates standardized folder structures under `C:\Accomplish\Employees\`.
*   **Repository Synchronization**: Clones the primary project repository into the local workspace.
*   **Documentation Generation**: Injects personalized `onboarding.md` and `setup.md` files with project-specific instructions.

### 5. Stakeholder Notification
Finalizes the workflow by dispatching a completion report to the team via Slack, including direct links to the generated GitHub onboarding assets.

## Project Structure

```text
Accomplish/
├── calendar_automation.py       # Core logic for Google Calendar integration
├── employee_config.md            # Primary human-readable configuration source
├── employee_config.json          # Machine-readable configuration alternative
├── deterministic_plan.json       # Execution engine blueprint and phase logic
├── fetch_github_issues.ps1       # GitHub REST API interface (PowerShell)
└── demo-project/                 # Sample repository for workspace testing
```

## Technical Specification

### Prerequisites
*   **Runtime**: Python 3.8+
*   **Shell**: PowerShell 5.1+ (Windows environment recommended)
*   **Dependencies**: `google-auth`, `google-auth-oauthlib`, `google-api-python-client`

### Environment Variables
The following secrets must be configured in the execution environment:
*   `GITHUB_TOKEN`: PAT with repository write access.
*   `SLACK_BOT_TOKEN`: Token with `chat:write` permissions.

### Execution
To initiate the full onboarding workflow:
```bash
python calendar_automation.py --config employee_config.md
```

## Configuration Schema

The `employee_config.md` uses a YAML-like structure inside Markdown to define variables:

| Field | Description | Example |
| :--- | :--- | :--- |
| `employee.name` | Legal name | Sarah Chen |
| `employee.start_date` | ISO 8601 date | 2026-04-01 |
| `calendar.timezone` | Canonical TZ ID | Asia/Kolkata |
| `github.repo` | Destination repo | accomplish-onboarding |

## Security and Compliance
All sensitive credentials (`credentials.json`, `token.pickle`) are excluded from repository tracking via `.gitignore`. The system uses OAuth 2.0 and scoped Personal Access Tokens to maintain a principle of least privilege.
