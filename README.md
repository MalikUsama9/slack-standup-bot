# Slack Standup Bot

A Python bot that automates daily standups in Slack and works with Monday.com boards.

## Features
- Sends standup notifications
- Collects and handles team responses
- Integrates with Monday.com

## Tech Stack
Python, Slack, Monday.com

## Setup

1. Clone the repository:
```bash
git clone https://github.com/MalikUsama9/slack-standup-bot.git
cd slack-standup-bot
```

2. Create and activate a virtual environment (Windows):
```bash
python -m venv .venv
.venv\Scripts\activate
```

3. Install the dependencies:
```bash
pip install -r requirements.txt
```

4. Copy `.env.example` to `.env` and add your own tokens.

5. Run the bot:
```bash
python main.py
```
