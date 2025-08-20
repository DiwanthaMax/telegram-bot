import os
import re
import asyncio
from urllib.parse import unquote, unquote_plus

import requests
from bs4 import BeautifulSoup
from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, ContextTypes, filters
#from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup

# ======================
# Configuration
# ======================
BOT_TOKEN = os.environ.get("BOT_TOKEN") or "PUT-YOUR-BOT-TOKEN-HERE"
USER_AGENT = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
              "(KHTML, like Gecko) Chrome/123.0.0.0 Safari/537.36")


# ======================
# Core: Fetch + Extract
# ======================
def fetch_html(url: str) -> str:
    """Fetch page HTML with a browser-like User-Agent."""
    resp = requests.get(
        url,
        headers={"User-Agent": USER_AGENT},
        timeout=20,
        allow_redirects=True,
    )
    resp.raise_for_status()
    # requests will decode gzip/deflate automatically and set resp.text via apparent encoding
    return resp.text


TELEGRAM_PATTERNS = [
    r'https?://(?:t\.me|telegram\.me)/[^\s"\'<>]+?\?start=[^"\'>\s]+',
    r'tg://resolve\?domain=[^\s"\'<>]+?&start=[^"\'>\s]+'
]


def extract_start_links(html: str):
    """Return a sorted list of unique Telegram start links found in the HTML or embedded strings."""
    candidates = set()

    # Prepare multiple text variants to catch escaped/encoded forms
    variants = [html]
    try:
        variants.append(unquote_plus(html))
        variants.append(unquote(html))
    except Exception:
        pass

    # 1) Regex search on raw and decoded variants (including \/ unescape)
    for text in list(variants):
        for pat in TELEGRAM_PATTERNS:
            for m in re.findall(pat, text):
                candidates.add(m)
        text2 = text.replace("\\/", "/")
        for pat in TELEGRAM_PATTERNS:
            for m in re.findall(pat, text2):
                candidates.add(m)

    # 2) Parse <a href="..."> links
    try:
        soup = BeautifulSoup(html, "html.parser")
        for a in soup.find_all("a", href=True):
            href = a["href"]
            for pat in TELEGRAM_PATTERNS:
                if re.search(pat, href):
                    candidates.add(href)
    except Exception:
        pass

    # Clean up common trailing punctuation
    # Clean up common trailing punctuation
    cleaned = set()
    for c in candidates:
        cleaned.add(c.strip(')"\',;<> '))

    return sorted(cleaned)


# ======================
# Bot Handlers
# ======================
HELP_TEXT = (
    "Send me any webpage URL and I'll fetch it and extract Telegram bot start links "
    "(like https://t.me/<bot>?start=<code>).\n\n"
    "• You can send multiple URLs in one message.\n"
    "• I also try to detect tg://resolve links.")


async def cmd_start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("Hi! 👋\n" + HELP_TEXT)


async def cmd_help(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(HELP_TEXT)


URL_PATTERN = re.compile(r'https?://[^\s<>()"]+')


def normalize_possible_url(text: str):
    text = text.strip()
    # If user pasted something like example.com/path
    if not text.startswith(
        ("http://", "https://")) and "." in text and " " not in text:
        return "http://" + text
    return text


async def handle_text(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = (update.message.text or "").strip()
    urls = URL_PATTERN.findall(text)

    # If no explicit http(s) URLs, try to treat whole message as a single URL
    if not urls and text:
        urls = [normalize_possible_url(text)]

    if not urls:
        await update.message.reply_text(
            "Please send a webpage URL (you can paste multiple URLs too).")
        return

    results = []
    loop = asyncio.get_running_loop()

    for url in urls:
        try:
            html = await loop.run_in_executor(None, fetch_html, url)
            links = await loop.run_in_executor(None, extract_start_links, html)
            if links:
                #block = "From " + url + ":\n" + "\n" + "\n" + "\n".join(links)
                block = "Here is your link" + ":\n" + "\n" + "\n" + "\n".join(
                    links)
            else:
                block = "From " + url + "\n" + ": No Telegram start link found."
        except Exception as e:
            block = f"From {url}: Error: {e}"
        results.append(block)

    reply = "\n\n".join(results)
    # Telegram messages are limited; split if very long
    if len(reply) <= 4000:
        await update.message.reply_text(reply)
    else:
        # split on paragraph boundaries
        chunks = []
        current = []
        count = 0
        for part in results:
            if count + len(part) + 2 > 3900:
                chunks.append("\n\n".join(current))
                current = [part]
                count = len(part)
            else:
                current.append(part)
                count += len(part) + 2
        if current:
            chunks.append("\n\n".join(current))
        for ch in chunks:
            await update.message.reply_text(ch)


def main():
    token = BOT_TOKEN
    if not token or token == "PUT-YOUR-BOT-TOKEN-HERE":
        raise RuntimeError(
            "Please set BOT_TOKEN environment variable or edit the file with your bot token."
        )

    app = ApplicationBuilder().token(token).build()

    app.add_handler(CommandHandler("start", cmd_start))
    app.add_handler(CommandHandler("help", cmd_help))
    app.add_handler(
        MessageHandler(filters.TEXT & ~filters.COMMAND, handle_text))

    # Long polling (simple to deploy anywhere)
    print("Bot is starting with long polling...")
    app.run_polling(close_loop=False)


if __name__ == "__main__":
    main()
