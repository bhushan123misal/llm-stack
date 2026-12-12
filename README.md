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
| `compare.py` | Runs the same long prompt on several models and compares memory, load time and speed | `/api/generate`, `/api/ps` |

```
uv run stage1_hosting/ask.py "What is the capital of France?"
uv run stage1_hosting/stream.py "Write a haiku about the sea."
uv run stage1_hosting/chat.py
uv run stage1_hosting/temperature.py
uv run stage1_hosting/compare.py llama3.2 qwen3:14b
```

In `chat.py`, the token count after each answer grows every turn. That's the history being resent.

In `temperature.py`, the three answers at 0 are identical word for word. At 0.7 they share the first few words and then drift apart. At 1.5 they drift further. The first words barely change even at 1.5, because the model is very sure how such a story starts.

### Bigger models write slower

`compare.py` on an M5 Pro (24GB), with a ~1,000-token prompt and a 200-token answer:

| Model | On disk | In memory | On GPU | Load | Read | Write |
| --- | --- | --- | --- | --- | --- | --- |
| `llama3.2` (3B) | 2.0GB | 2.3GB | 100% | 1.2s | 2,445 tokens/s | 100 tokens/s |
| `qwen3:14b` (14B) | 9.3GB | 9.3GB | 100% | 2.6s | 594 tokens/s | 27 tokens/s |

- `qwen3:14b` is 4.6x the size and writes 3.7x slower. Every new token means reading all the weights once, so writing speed is limited by how fast memory moves data.
- The small model falls a little short of 4.6x because fixed costs per token weigh more on it. 9.3GB × 27 tokens/s is about 250GB/s of weights read, while 2.0GB × 100 tokens/s is only about 200GB/s.
- Reading the prompt is 20 to 25 times faster than writing, because all its tokens are processed together instead of one at a time.

Download the bigger model with `ollama pull qwen3:14b` (about 9GB).

On an M5 Pro with `llama3.2`, it writes about 110 tokens per second.
