# SSH Honeypot & Attack Monitoring Dashboard

A Python-based SSH honeypot designed to simulate an SSH service, capture failed login attempts, and visualize suspicious login activity through a web dashboard.

## Project Overview

An SSH honeypot is a deliberately exposed service designed to attract and observe connection attempts. This project simulates an SSH authentication service in a controlled local environment.

It records connection metadata, including client IP addresses, attempted usernames, and timestamps. The collected data is stored in an SQLite database and displayed through a Flask dashboard.

**The honeypot does not provide shell access and does not store submitted passwords.**

## Features

- SSH connection handling using Paramiko.
- Captures client IP addresses and attempted usernames.
- Records failed authentication attempts.
- Stores events in an SQLite database.
- Tracks total attempts and unique IP addresses.
- Identifies the most frequently targeted usernames and IP addresses.
- Visualizes attack activity using Chart.js.
- Automatically refreshes the dashboard every 10 seconds.
- Logs events for monitoring and debugging.

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Main programming language |
| Paramiko | SSH protocol handling |
| SQLite | Event storage |
| Flask | Web dashboard |
| HTML & CSS | Dashboard interface |
| JavaScript | Chart integration |
| Chart.js | Attack activity visualization |

## Project Structure

```text
ssh-honeypot/
│
├── honeypot.py
├── database.py
├── dashboard.py
├── requirements.txt
├── README.md
├── .gitignore
│
├── static/
│   └── chart.umd.min.js
│
└── logs/
```

Runtime files such as the SQLite database, logs, SSH private key, and virtual environment are excluded from version control.

## Installation

### 1. Clone the repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
cd ssh-honeypot
```

### 2. Create a virtual environment

```bash
python -m venv .venv
```

Activate it on Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

## Running the Project

You need two terminals.

### Terminal 1: Start the SSH Honeypot

```bash
python honeypot.py
```

The honeypot listens locally at:

```text
127.0.0.1:2222
```

### Terminal 2: Start the Dashboard

```bash
python dashboard.py
```

Open the dashboard in your browser:

```text
http://127.0.0.1:5000/
```

## Testing the Honeypot

Use a second terminal to make a test SSH connection:

```bash
ssh -p 2222 testuser@127.0.0.1
```

Enter a dummy password when prompted.

The honeypot should reject authentication and record the attempt.

Refresh the dashboard or wait for its automatic refresh to see the new event.

## Data Collection

The project records:

- Client IP address
- Attempted username
- Timestamp
- Authentication result

**Passwords are deliberately not collected or stored.**

## Security Disclaimer

This project is intended for educational purposes and controlled cybersecurity lab environments.

- The SSH service is configured to listen on localhost (`127.0.0.1`).
- Authentication attempts are always rejected.
- No real shell or system access is provided.
- Passwords are not stored.
- Do not expose this development honeypot to public networks without additional security review, hardening, and appropriate infrastructure.

## Learning Outcomes

Through this project, I explored:

- SSH protocol fundamentals.
- Python socket programming.
- SSH authentication handling with Paramiko.
- SQLite database operations.
- Flask web application development.
- Logging and monitoring.
- Basic attack data analysis and visualization.

## Author

Developed as a hands-on cybersecurity and Python project.
