"""Run the same prompt on several models and compare their memory use and speed.

Writing each token means reading every weight once, so writing speed is limited by how
fast memory can move data: a model twice the size writes about half as fast.
Reading the prompt is different: all its tokens are processed together, so it's much faster.

Usage: uv run stage1_hosting/compare.py llama3.2 qwen3:14b
"""

import os
import sys

import requests

OLLAMA_URL = os.environ.get("OLLAMA_URL", "http://localhost:11434")
models = sys.argv[1:] or ["llama3.2", "qwen3:14b"]

# A long prompt (about 1,000 tokens), so the reading speed is measured on real work.
price_list = "\n".join(f"Item {i} costs {i * 7 % 100} dollars." for i in range(1, 101))
prompt = f"Here is a price list:\n{price_list}\n\nIgnore the list and write a long story about a shopkeeper."


def call(method, path, body=None):
    response = requests.request(method, f"{OLLAMA_URL}{path}", json=body, timeout=600)
    if not response.ok:
        sys.exit(f"Error {response.status_code}: {response.json().get('error', response.text)}")
    return response.json()


def full_name(model):
    return model if ":" in model else f"{model}:latest"


disk_sizes = {m["name"]: m["size"] for m in call("GET", "/api/tags")["models"]}

print(f"{'model':<14}{'on disk':>9}{'in memory':>11}{'on GPU':>8}{'load':>7}{'read':>12}{'write':>12}")
results = []
for model in models:
    # Unload everything first, so each model starts cold and has the memory to itself.
    for loaded in call("GET", "/api/ps")["models"]:
        call("POST", "/api/generate", {"model": loaded["name"], "keep_alive": 0})

    data = call("POST", "/api/generate", {
        "model": model,
        "prompt": prompt,
        "stream": False,
        "think": False,  # thinking models would otherwise reason first and skew the count
        "options": {"temperature": 0, "num_predict": 200},  # same answer length for every model
    })

    memory = next(m for m in call("GET", "/api/ps")["models"] if m["name"] == full_name(model))
    disk = disk_sizes[full_name(model)] / 1e9
    read = data["prompt_eval_count"] / data["prompt_eval_duration"] * 1e9
    write = data["eval_count"] / data["eval_duration"] * 1e9
    results.append((model, disk, write))

    print(
        f"{model:<14}{disk:>7.1f}GB{memory['size'] / 1e9:>9.1f}GB"
        f"{memory['size_vram'] / memory['size']:>8.0%}{data['load_duration'] / 1e9:>6.1f}s"
        f"{read:>8.0f} t/s{write:>8.0f} t/s"
    )

first, first_disk, first_write = results[0]
for model, disk, write in results[1:]:
    print(f"\n{model} is {disk / first_disk:.1f}x the size of {first} and writes {first_write / write:.1f}x slower.")
