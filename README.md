# 丞相賞金台 · Chancellor's Bounty Board

Fly.io Hack-mas 2026 entry. An ugly-sweater Chancellor agent that ranks sample hackathons by **expected value per hour** (prize × win probability ÷ hours), counts down to each deadline, and issues one decree per day (今日之旨).

- **Runs on:** a Fly.io Sprite (`chancellor-bounty-board`), Python stdlib only (`app.py`, port 8080)
- **Connector:** Sprites **GitHub connector** via the internal gateway (`sprite.internal/v1/gateway/github/...`) — the app calls `/user` through the gateway to show the connected GitHub account. No credentials in code.
- **Data:** sample data only — invented contests, prizes and odds.
- **Deploy:** `deploy.py` + GitHub Actions workflow using the Sprites API (token from Actions secret).
