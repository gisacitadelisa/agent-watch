"""Report changes to Telegram instead of printing. Token and chat id
come from the environment; nothing secret in code."""
import os, urllib.parse, urllib.request
from agent_watch import Check, watch

def telegram_report(name, value):
    token = os.environ["TELEGRAM_BOT_TOKEN"]
    chat = os.environ["TELEGRAM_CHAT_ID"]
    text = urllib.parse.urlencode(
        {"chat_id": chat, "text": f"[changed] {name}: {value}"})
    urllib.request.urlopen(
        f"https://api.telegram.org/bot{token}/sendMessage",
        data=text.encode(), timeout=30)

if __name__ == "__main__":
    watch([Check("example", lambda: "ok", 3600)], telegram_report)
