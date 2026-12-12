"""Ask the same question several times at different temperatures and compare the answers.

The model outputs a probability for every possible next token. Temperature decides how
those are used: at 0 it always picks the most likely token, so every run is identical.
Higher values flatten the odds, so unlikely tokens get picked more often.

Usage: uv run stage1_hosting/temperature.py "Write the opening sentence of a story about a lighthouse keeper."
"""

import os
import sys

import requests

OLLAMA_URL = os.environ.get("OLLAMA_URL", "http://localhost:11434")
MODEL = os.environ.get("MODEL", "llama3.2")

question = " ".join(sys.argv[1:]) or "Write the opening sentence of a story about a lighthouse keeper."

for temperature in [0, 0.7, 1.5]:
    print(f"\ntemperature {temperature}")
    for _ in range(3):
        response = requests.post(
            f"{OLLAMA_URL}/api/generate",
            json={
                "model": MODEL,
                "prompt": question,
                "stream": False,
                # num_predict caps the answer length, so a wild answer can't run on forever.
                "options": {"temperature": temperature, "num_predict": 40},
            },
            timeout=300,
        )
        if not response.ok:
            sys.exit(f"Error {response.status_code}: {response.json().get('error', response.text)}")
        print("  ", response.json()["response"].strip().replace("\n", " "))
