# Multi-platform AI assistant

Run a Gemini chat assistant on Telegram, Discord or both. Each adapter accepts text, photos, audio and PDFs. MySQL stores conversation history by platform and account. Gemini receives the submitted content and up to ten recent messages.

## Setup

```sh
git clone https://github.com/tx-zendr/Multi-Platform-Ai-Assistant.git
cd Multi-Platform-Ai-Assistant
python -m venv venv
```

Activate the environment using `venv\Scripts\Activate.ps1` in PowerShell or `source venv/bin/activate` on macOS or Linux. Install the dependencies with `python -m pip install -r requirements.txt`.

1. Create a MySQL database named `bot` and a user with access to it. In the MySQL client, run `USE bot;` followed by `SOURCE database/schema.sql;` from the repository root. Review the [schema](database/schema.sql) first for existing databases.
2. Copy [.env.example](.env.example) to `.env`. Fill in the database credentials, Gemini API key and the token for each adapter you intend to run. Legacy `Telebot` and `Discord` token names still work.
3. For Discord, enable the Message Content intent. Start each adapter from the repository root in a separate activated terminal.

| Platform | Command | Quick check |
| --- | --- | --- |
| Telegram | `python -m bots.telebot` | Send `/start`, then a question |
| Discord | `python -m bots.discord_bot` | Send `$hello`, then a question |

## Conversation history and retrieval

Telegram's `/clear` deletes the sender's Telegram messages from MySQL. It leaves vector documents untouched. Discord now has its own history. Earlier Discord messages saved under Telegram cannot be reassigned automatically.

Text prompts also search a local Chroma collection. To populate it, use [ChromaManager.add_document](vector_db/chroma_manager.py) with a globally unique chunk ID and a user ID such as `telegram:123` or `discord:456`. Reindex previously unprefixed documents after verifying ownership. Sending a file to the bot does not automatically index it.
