# Бот графіка відключень (Львівобленерго)

Кожні 5 хвилин перевіряє графік для групи 5.2 і пише в Telegram,
якщо графік змінився або з'явився новий (наприклад, на завтра).
Якщо нічого не змінилося, мовчить.

## Налаштування

1. Telegram: @BotFather -> /newbot -> збережи токен (нікому не показуй).
2. Створи групу для родини, додай туди бота й напиши в ній будь-що.
3. Дізнайся id групи: відкрий у браузері
   https://api.telegram.org/bot<ТОКЕН>/getUpdates
   і знайди "chat":{"id": -100...}. Це і є TELEGRAM_CHAT_ID.
4. GitHub: створи публічний репозиторій і завантаж туди ці файли
   (notify.py, state.json, README.md і папку .github/workflows/check.yml).
5. Repo -> Settings -> Secrets and variables -> Actions -> New repository secret:
   - TELEGRAM_TOKEN
   - TELEGRAM_CHAT_ID
6. Repo -> Actions -> check-schedule -> Run workflow (перший запуск вручну).

Інша група: змін GROUP у файлі .github/workflows/check.yml.
