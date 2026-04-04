<<<<<<< HEAD
# Accomplish: Employee Onboarding Automation 🚀

Accomplish is a powerful automation tool designed to streamline the onboarding experience for new hires. It bridges the gap between administrative setup and engineering workflows by automating calendar scheduling and tracking onboarding progress.

---

## ✨ Key Features

- **📅 Smart Calendar Automation**: Automatically schedules Day 1 Standups, Manager 1:1s, and Team Welcome meetings via Google Calendar API.
- **⚙️ Config-Driven Onboarding**: Manage employee details, roles, and schedules using simple Markdown or JSON configuration files.
- **🌐 Timezone Aware**: Built-in support for different regions (IST, PST, UTC, etc.) to ensure meetings are scheduled accurately.
- **🐙 GitHub Integration**: PowerShell scripts to fetch and verify onboarding-related issues directly from your repositories.
- **📊 Plan Visualization**: Generates deterministic plans for onboarding tasks to ensure nothing is missed.

---

## 🛠️ Project Structure

```text
Accomplish/
├── calendar_automation.py   # Main logic for Google Calendar scheduling
├── employee_config.md        # Human-readable employee onboarding config
├── employee_config.json      # Machine-readable employee config
├── fetch_github_issues.ps1   # Script to track GitHub onboarding issues
├── check_sarah_issue.ps1     # Specific issue verification script
├── deterministic_plan.json   # Generated onboarding task plan
└── demo-project/             # Reference project for new hires
```

---

## 🚀 Getting Started

### 1. Prerequisites
- Python 3.8+
- A Google Cloud Project with the Calendar API enabled.
- `credentials.json` (OAuth 2.0 Client ID) in the root directory.

### 2. Installation
Install the required Python dependencies:
```bash
pip install google-auth google-auth-oauthlib google-api-python-client
```

### 3. Usage
Run the calendar automation script with your config:
```bash
python calendar_automation.py --config employee_config.md
```

For GitHub issue tracking:
```powershell
./fetch_github_issues.ps1
```

---

## 📄 Configuration
The `employee_config.md` file allows you to define:
- Employee name, role, and team.
- Start date and timezone.
- Custom meeting types and times.
- GitHub owner and repository details.

---

## 🛡️ Security
Sensitive files such as `credentials.json` and `token.pickle` are excluded from version control via `.gitignore` to maintain security.

---

## 🤝 Contributing
Contributions are welcome! Feel free to open an issue or submit a pull request to improve the onboarding experience.

---
Built with ❤️ by [Akash-How](https://github.com/Akash-How)
=======
# accomplish-onboarding
AI-powered onboarding autopilot that converts structured employee configs into real system actions (folders, GitHub issues, calendar events, Slack notifications).
>>>>>>> 0e085c98ef837fa620f1a7ccbee61d4279d4b864
