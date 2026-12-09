# Перевіряє графік відключень Львівобленерго для однієї групи
# і пише в Telegram, якщо щось змінилося.
import json
import os
import re
import urllib.parse
import urllib.request

GROUP = os.environ.get("GROUP", "5.2")
TOKEN = os.environ["TELEGRAM_TOKEN"]
CHAT_ID = os.environ["TELEGRAM_CHAT_ID"]
URL = "https://api.loe.lviv.ua/api/menus?page=1&type=photo-grafic&jsonld=1"
STATE_FILE = "state.json"


def fetch_json():
    req = urllib.request.Request(URL, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)


def html_to_text(html):
    # кожен <p> стає окремим рядком
    html = html.replace("</p>", "\n")
    return re.sub(r"<[^>]+>", "", html)


def parse(data):
    # повертає {"10.12.2026": {"text": "...", "time": "21:36"}}
    result = {}
    for item in data["hydra:member"][0]["menuItems"]:
        text = html_to_text(item.get("rawHtml") or "")
        date = re.search(r"на (\d\d\.\d\d\.\d{4})", text)
        line = re.search(r"Група " + re.escape(GROUP) + r"\.\s*(.+)", text)
        time = re.search(r"станом на (\d\d:\d\d)", text)
        if date and line:
            result[date.group(1)] = {
                "text": line.group(1).strip(),
                "time": time.group(1) if time else "",
            }
    return result


def send(message):
    body = urllib.parse.urlencode({"chat_id": CHAT_ID, "text": message}).encode()
    url = f"https://api.telegram.org/bot{TOKEN}/sendMessage"
    urllib.request.urlopen(url, data=body, timeout=30).read()


def build_messages(old, new):
    messages = []
    for date, info in new.items():
        if date not in old:
            messages.append(f"💡 Графік на {date}, група {GROUP}:\n{info['text']}")
        elif old[date]["text"] != info["text"]:
            messages.append(
                f"⚠️ Зміна на {date}, група {GROUP}!\n"
                f"Було: {old[date]['text']}\n"
                f"Стало: {info['text']}\n"
                f"(станом на {info['time']})"
            )
    return messages


def main():
    new = parse(fetch_json())
    if not new:
        raise SystemExit("Не знайшла групу " + GROUP + " на сайті")
    try:
        with open(STATE_FILE, encoding="utf-8") as f:
            old = json.load(f)
    except FileNotFoundError:
        old = {}

    for message in build_messages(old, new):
        send(message)

    with open(STATE_FILE, "w", encoding="utf-8") as f:
        json.dump(new, f, ensure_ascii=False, indent=2)


if __name__ == "__main__":
    main()
