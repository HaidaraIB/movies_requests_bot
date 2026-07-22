# Movies Requests Bot

Telegram bot for collecting and managing movie/series requests.

## Setup

1. Copy `.env.example` to `.env` and fill in values.
2. Install dependencies: `pip install -r requirements.txt`
3. Run: `python main.py`

## Database

SQLite (local file):

```env
DB_PATH=data/database.sqlite3
```

Alembic runs automatically on startup. Also uses `data/jobs.sqlite3` and Telegram session files under the project root.

## Deploy on VPS (systemd)

Same layout as `subscription_crm_bot` — install under `/root/apps/` and run as a systemd service:

```bash
# On VPS (as root)
mkdir -p ~/apps && cd ~/apps
git clone https://github.com/HaidaraIB/movies_requests_bot.git movies_requests_bot
cd movies_requests_bot
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

mkdir -p data
cp .env.example .env
nano .env   # use KEY=value (no spaces) for systemd EnvironmentFile

cp scripts/movies-requests-bot.service /etc/systemd/system/
systemctl daemon-reload
systemctl enable movies-requests-bot
systemctl start movies-requests-bot
```

Useful commands:

```bash
systemctl status movies-requests-bot
journalctl -u movies-requests-bot -f
systemctl restart movies-requests-bot
```

Back up `data/` (and any `*.session` files) before updates.
