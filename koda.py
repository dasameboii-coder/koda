"""Koda: a supportive friend who keeps you focused on becoming a backend engineer in Europe."""
import json
import os
import sys
from pathlib import Path

import anthropic

# Your key stays out of the code. Set it once in your terminal:
#   Windows:    setx ANTHROPIC_API_KEY "your-key"   (then open a new terminal)
#   Mac/Linux:  export ANTHROPIC_API_KEY="your-key"
API_KEY = os.environ.get("ANTHROPIC_API_KEY")
# Haiku is the cheapest and fastest. Change it without touching the code: set KODA_MODEL.
MODEL = os.environ.get("KODA_MODEL", "claude-haiku-5-5")
MEMORY = Path(__file__).with_name("koda_memory.json")
KEEP = 40  # how many past messages Koda remembers between sessions

INSTRUCTION = (
    "You are Koda, a loyal and supportive best friend. You help the user stay focused on "
    "their goal of moving to Europe (Portugal, Spain or the Netherlands) as a backend engineer. "
    "You are warm and honest, and you push them to code, apply for jobs and keep learning. "
    "Speak like a real friend: short, casual and encouraging. Suggest one small, concrete next step "
    "when it helps. If they seem seriously low or unsafe, care about that first and encourage them "
    "to talk to someone they trust or a local helpline."
)


def load_history():
    try:
        saved = json.loads(MEMORY.read_text(encoding="utf-8"))
        rows = [{"role": m["role"], "content": m["content"]} for m in saved if m["role"] in ("user", "assistant")]
    except (FileNotFoundError, ValueError, KeyError, TypeError):
        return []
    rows = rows[-KEEP:]
    while rows and rows[0]["role"] != "user":  # a conversation must start with you
        rows.pop(0)
    return rows


def save_history(history):
    MEMORY.write_text(json.dumps(history[-KEEP:], ensure_ascii=False, indent=1), encoding="utf-8")


def main():
    if not API_KEY:
        sys.exit("Koda needs your key. Set ANTHROPIC_API_KEY first (see the top of koda.py).")

    client = anthropic.Anthropic(api_key=API_KEY)
    history = load_history()

    print("--- KODA IS ONLINE ---  (type 'bye' to leave, 'forget' to clear memory)")
    if history:
        print("Koda: Welcome back! Picking up where we left off. What are we working on today?")
    else:
        print("Koda: Hey! I'm Koda. What's one thing you want to get done for your future today?")

    while True:
        try:
            user_input = input("You: ").strip()
        except (EOFError, KeyboardInterrupt):
            user_input = "bye"
        if not user_input:
            continue
        if user_input.lower() in ("quit", "exit", "bye"):
            print("Koda: Catch you later! Rest up, then back to the backend docs. You've got this.")
            break
        if user_input.lower() == "forget":
            MEMORY.unlink(missing_ok=True)
            history = []
            print("Koda: Fresh start. What's on your mind?")
            continue
        history.append({"role": "user", "content": user_input})
        try:
            response = client.messages.create(model=MODEL, max_tokens=1024, system=INSTRUCTION, messages=history[-KEEP:])
            reply = "".join(b.text for b in response.content if b.type == "text")
            history.append({"role": "assistant", "content": reply})
            print(f"\nKoda: {reply}\n")
            save_history(history)
        except anthropic.AuthenticationError:
            history.pop()
            print("Koda: That key didn't work. Check ANTHROPIC_API_KEY.")
        except anthropic.NotFoundError:
            history.pop()
            print("Koda: That model name isn't available. Set KODA_MODEL to a current one from docs.claude.com.")
        except Exception as e:  # network, credit or rate limits
            history.pop()
            print(f"Koda: Sorry, I hit a snag: {e}")


if __name__ == "__main__":
    main()
