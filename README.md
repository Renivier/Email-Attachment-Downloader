# 📨 Automatic Email Attachment Downloader
### *Because manual downloads are for people who enjoy suffering.*

Welcome to the pinnacle of over-engineering. This script exists because clicking "Download" on a `.png` was apparently too much work for your refined, future-CE-degree-holding fingers. It uses IMAP to stalk your inbox and snatch attachments like a digital pickpocket.

## 🎭 "Features" (Or why this is better than your manual labor)

- **Memory of an Elephant**: Uses `checkpoint.json` so it doesn't download that 4MB meme from your friend for the 50th time. It remembers. It always remembers.
- **The "Karen" Filter**: Sorts files into `Safe` and `Dangerous`. If it sees a `.exe`, it puts it in the digital equivalent of a hazmat suit because we both know you'd accidentally double-click it otherwise.
- **Stalking Mode**: Includes a sender filter. On startup, it'll ask you for an email address to filter by. Type one, or just hit `Enter` to download from literally everyone who's ever emailed you. Your call.
- **Resurrection Logic**: If your internet dies (classic Türk Telekom moment), the script will try to reconnect every 10 seconds until it succeeds or the heat death of the universe occurs.
- **Type Hinting**: Because we're pretending to be professional "Engineers" now, aren't we?

## 🛠️ The "How to Not Break It" Guide

### 1. Prerequisites
- **Python 3.10+**: If you're still on 2.7, please exit the building.
- **Poetry**: Because managing dependencies manually is a hobby for people with way too much free time.

### 2. The Secret Sauce (`.env`)

Create a `.env` file. If you push this to a public repo without a `.gitignore`, don't cry to me when a script kiddie in Bulgaria starts sending spam from your account.

```env
EMAIL_ADDRESS=your_ego@gmail.com
EMAIL_APP_PASSWORD=abcd_efgh_ijkl_mnop
```

> **"What even is an App Password?"** you, probably.
>
> Gmail won't let you use your real password here because it has trust issues. Go to:
> **Google Account → Security → 2-Step Verification → App Passwords**
> Generate one, copy the 16-character string, paste it above. Don't lose it. Don't share it. Don't commit it.

### 3. Execution

If you've managed to install Poetry without breaking your OS:

```bash
poetry install
poetry run python main.py
```

The script will ask you one question on startup,  whether you want to filter by sender. Type an address or press `Enter` to skip. After that it runs silently until your internet betrays you or you `Ctrl+C` out of existence.

## 📂 The Anatomy of the Crime Scene

* `Mail_Attachments/Safe_Files/`: Where your "totally legitimate" homework lives.
* `Mail_Attachments/Dangerous_Files/`: Where the malware you definitely shouldn't run is quarantined.
* `checkpoint.json`: The only thing keeping this script from a recursive mental breakdown.
* `.env`: Your credentials. Treat it like your diary. Keep it private.

## 📌 Examples

1. Download all attachments from everyone:

```bash
poetry run python main.py
# Press Enter at the sender filter prompt
```

2. Download attachments only from a specific teacher:

```bash
poetry run python main.py
# Enter teacher_email@example.com at the prompt
```

3. Check attachments without downloading anything manually:

* Everything is automatically saved to `Safe_Files` or `Dangerous_Files`.

## ⚖️ Legal Disclaimer

This is simply a code written by some random called Ren. If you download a Trojan that wipes your hard drive and deletes your YKS entrance documents, that is a **"You"** problem. This script filters by extension, not by "common sense."

*Built with pure spite, excessive caffeine (I have nausea thanks to this), and a total disregard for hardware engineering.*
