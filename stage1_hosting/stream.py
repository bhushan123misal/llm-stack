"""Ask a local model one question and print the answer token by token as it is generated.

Usage: uv run stage1_hosting/stream.py "Write a haiku about the sea"
"""

import json
import os
import sys

import requests

OLLAMA_URL = os.environ.get("OLLAMA_URL", "http://localhost:11434")
MODEL = os.environ.get("MODEL", "llama3.2")

question = " ".join(sys.argv[1:]) or "Write a haiku about the sea."

# With "stream": True the server sends one small JSON object per line, one per token,
# and keeps the connection open until the answer is finished.
with requests.post(
    f"{OLLAMA_URL}/api/generate",
    json={"model": MODEL, "prompt": question, "stream": True},
    stream=True,
    timeout=300,
) as response:
    if not response.ok:
        sys.exit(f"Error {response.status_code}: {response.json().get('error', response.text)}")

    for line in response.iter_lines():
        chunk = json.loads(line)
        print(chunk["response"], end="", flush=True)

        # The last line has "done": true and carries the same timing stats as ask.py.
        if chunk["done"]:
            write_speed = chunk["eval_count"] / chunk["eval_duration"] * 1e9
            print(f"\n\n[wrote {chunk['eval_count']} tokens at {write_speed:.0f}/s]")
