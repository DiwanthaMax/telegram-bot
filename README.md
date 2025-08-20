# Telegram Link Extractor Bot

A Telegram bot that extracts hidden Telegram bot start links from a webpage you send.

**What it finds:**  
- `https://t.me/<bot>?start=<payload>`  
- `https://telegram.me/<bot>?start=<payload>`  
- `tg://resolve?domain=<bot>&start=<payload>`

It searches the raw HTML, decoded strings, and `<a href="...">` links.

---

## 1) Create your Telegram bot

1. Open Telegram and start a chat with **@BotFather**.  
2. Send `/newbot`, choose a name and a username (must end with `bot`).  
3. BotFather gives you a **BOT TOKEN** – keep it safe.

---

## 2) Run the bot locally (optional)

Requirements: Python 3.10+

```bash
python -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt

export BOT_TOKEN=123456:ABC-YourRealTokenHere   # Windows PowerShell: $env:BOT_TOKEN="..."
python app.py
```

Send your bot a message with a **webpage URL**. It will reply with any Telegram start links it finds.

---

## 3) Deploy options

### Option A — Replit (very easy)
1. Go to https://replit.com → Create Repl → Python.  
2. Upload `app.py` and `requirements.txt` (or drag-drop the ZIP).  
3. In **Secrets** (padlock icon), add a new secret: Key = `BOT_TOKEN`, Value = your bot token.  
4. Click **Run**. Keep the tab open to keep it alive (or use Replit's Always On if available).

### Option B — Render (robust & free tier)
1. Push these files to a GitHub repo.  
2. Go to https://render.com → **New +** → **Web Service** → Connect your repo.  
3. Environment = `Python 3`.  
4. Build Command: `pip install -r requirements.txt`  
5. Start Command: `python app.py`  
6. Add Environment Variable: `BOT_TOKEN = 123456:ABC...`  
7. Deploy.

> Note: A "Background Worker" is ideal, but a simple Web Service also works for long polling.

### Option C — Railway / Fly.io / Docker
Any platform that can run a long-lived Python process works. Set `BOT_TOKEN` in env vars and run `python app.py`.

---

## 4) Use it from your iPhone

1. Open Telegram on iPhone.  
2. Open a blog/article link in Safari → **Share** → **Copy**.  
3. Paste the link into your bot chat.  
   - You can also **forward** a message containing a URL from a group directly to your bot.

The bot replies with any `t.me/... ?start=...` or `tg://resolve?...&start=...` links it finds.

---

## Tips & Limits

- Some sites build the link **via JavaScript after load**. This simple bot fetches raw HTML; if the link is generated client-side, it might not be visible. (A headless browser would be needed for such pages.)
- Beware of sites that block bots or require cookies/auth.  
- If multiple URLs are pasted in one message, the bot checks them one by one and reports separately.

---

## Troubleshooting

- `Error: 403` or `Error: 503`: site blocks scraping or needs headers/cookies.  
- `telegram.error.TimedOut`: transient Telegram network issue — just try again.  
- Nothing found? Make sure the page actually contains a `?start=` link in the HTML or inline scripts.

---

## License

MIT
