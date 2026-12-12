# llm-stack

Building an LLM stack by hand on a Mac.

## Setup

1. Install [Ollama](https://ollama.com) with `brew install ollama`, then start the server with `ollama serve`.
2. Download the model with `ollama pull llama3.2` (about 2GB).
3. Install the Python dependencies with `uv sync`.

## Stage 1: talk to a hosted model

The scripts call the Ollama server over HTTP. They use `http://localhost:11434` and `llama3.2` unless you set `OLLAMA_URL` or `MODEL`.

| Script | What it does | Endpoint |
| --- | --- | --- |
| `ask.py` | Asks one question and prints the answer and how fast the model read and wrote | `/api/generate` |
| `stream.py` | Same, but prints the answer token by token as it is generated | `/api/generate` |
| `chat.py` | A conversation in the terminal. It resends the whole history each turn, because the server remembers nothing between requests | `/api/chat` |
| `temperature.py` | Asks the same question 3 times each at temperature 0, 0.7 and 1.5 | `/api/generate` |

```
uv run stage1_hosting/ask.py "What is the capital of France?"
uv run stage1_hosting/stream.py "Write a haiku about the sea."
uv run stage1_hosting/chat.py
uv run stage1_hosting/temperature.py
```

In `chat.py`, the token count after each answer grows every turn. That's the history being resent.

In `temperature.py`, the three answers at 0 are identical word for word. At 0.7 they share the first few words and then drift apart. At 1.5 they drift further. The first words barely change even at 1.5, because the model is very sure how such a story starts.

On an M5 Pro with `llama3.2`, it writes about 110 tokens per second.
