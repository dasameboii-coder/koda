# Koda

A friendly AI chat buddy in the terminal, built on Claude. Koda keeps you focused on becoming a backend engineer in Europe, and remembers your last 40 messages between sessions.

## Run it

1. Get an API key at platform.claude.com and add a little credit. This is billed separately from a Claude.ai subscription.
2. Install: `pip install -r requirements.txt`
3. Set the key (Windows: `setx ANTHROPIC_API_KEY "your-key"`, then open a new terminal).
4. Run: `python koda.py`

Type `bye` to leave and `forget` to clear Koda's memory. To use another model, set `KODA_MODEL`.

Your chats are saved in `koda_memory.json` on your computer, and sent to Anthropic to get replies. Don't share passwords or private details with Koda.
