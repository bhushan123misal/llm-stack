"""Ask a local model one question and print the answer and how fast it was.

Usage: uv run stage1_hosting/ask.py "What is the capital of France?"
"""

import os
import sys

import requests

OLLAMA_URL = os.environ.get("OLLAMA_URL", "http://localhost:11434")
MODEL = os.environ.get("MODEL", "llama3.2")

question = " ".join(sys.argv[1:]) or "What is the capital of France?"

# One POST with a JSON body. "stream": False means the whole answer comes back in one response.
response = requests.post(
    f"{OLLAMA_URL}/api/generate",
    json={"model": MODEL, "prompt": question, "stream": False},
    timeout=300,
)
if not response.ok:
    sys.exit(f"Error {response.status_code}: {response.json().get('error', response.text)}")

data = response.json()
print(data["response"])

# Ollama reports durations in nanoseconds.
# Reading the prompt happens all at once; writing the answer happens one token at a time.
read_speed = data["prompt_eval_count"] / data["prompt_eval_duration"] * 1e9
write_speed = data["eval_count"] / data["eval_duration"] * 1e9
print(
    f"\n[read {data['prompt_eval_count']} tokens at {read_speed:.0f}/s · "
    f"wrote {data['eval_count']} tokens at {write_speed:.0f}/s · "
    f"model load {data['load_duration'] / 1e9:.1f}s]"
)
