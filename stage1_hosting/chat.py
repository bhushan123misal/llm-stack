"""Have a conversation with a local model in the terminal.

The server remembers nothing between requests, so this script keeps the whole
conversation in a list and sends all of it with every new message.

Usage: uv run stage1_hosting/chat.py   (an empty line or Ctrl-D quits)
"""

import json
import os
import sys

import requests

OLLAMA_URL = os.environ.get("OLLAMA_URL", "http://localhost:11434")
MODEL = os.environ.get("MODEL", "llama3.2")

messages = [{"role": "system", "content": "You are a helpful assistant. Keep answers short."}]

while True:
    try:
        question = input("\nyou> ").strip()
    except (EOFError, KeyboardInterrupt):
        break
    if not question:
        break

    messages.append({"role": "user", "content": question})

    with requests.post(
        f"{OLLAMA_URL}/api/chat",
        json={"model": MODEL, "messages": messages, "stream": True},
        stream=True,
        timeout=300,
    ) as response:
        if not response.ok:
            sys.exit(f"Error {response.status_code}: {response.json().get('error', response.text)}")

        print("model> ", end="", flush=True)
        answer = ""
        for line in response.iter_lines():
            chunk = json.loads(line)
            piece = chunk["message"]["content"]
            print(piece, end="", flush=True)
            answer += piece
            if chunk["done"]:
                # Watch this number grow each turn: it is the whole history being resent.
                print(f"\n[sent {chunk['prompt_eval_count']} tokens of conversation]")

    messages.append({"role": "assistant", "content": answer})
