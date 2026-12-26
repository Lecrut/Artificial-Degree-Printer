"""How many clients the proxy serves at once: 1, 2, 3, 4 and 5 ask together, and the tokens per second of all of them
are compared with those of one. Requests that wait in a queue give the same number as one client; requests answered
side by side give a higher one. (Wall time below the sum of the clients' times proves nothing: a queued client's time
includes its waiting.)

    python proxy_test.py            1-5 clients
    python proxy_test.py 2 4        only these

The key, the address and the model are those of the harness: `CABBAGE_API_KEY`, `CABBAGE_URL`, `HARNESS_CABBAGE_LRM_MODEL`
from the environment or `.env`. A run of the harness on the same proxy at the same time makes the numbers lower."""

from __future__ import annotations

import json
import os
import sys
import time
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor

from adk.core.connection import CABBAGE_DEFAULT_MODEL, CABBAGE_DEFAULT_URL, load_dotenv_file

ANSWER_TOKENS = 400  # every answer is cut here, so that the clients have equal work
WORTH_IT = 1.15  # one more client pays off when the whole goes at least this much faster


def _request(path: str, body: dict | None = None) -> urllib.request.Request:
    base = os.environ.get("CABBAGE_URL", CABBAGE_DEFAULT_URL).rstrip("/")
    headers = {"Authorization": f"Bearer {os.environ.get('CABBAGE_API_KEY', '')}", "Content-Type": "application/json"}
    return urllib.request.Request(f"{base}{path}", data=json.dumps(body).encode("utf-8") if body else None, headers=headers)


def ask(client: int) -> dict[str, float]:
    """One answer: its time, the time to its first piece and its tokens as the server counts them."""
    body = {
        "model": os.environ.get("HARNESS_CABBAGE_LRM_MODEL", CABBAGE_DEFAULT_MODEL), "stream": True, "think": False,
        "options": {"num_predict": ANSWER_TOKENS, "num_ctx": 32768},  # the context the harness asks for
        "messages": [{"role": "user", "content": f"Client {client}: explain in 600 words how GPU memory bandwidth affects LLM token generation speed."}],
    }
    started, first, pieces, tokens = time.perf_counter(), 0.0, 0, 0
    with urllib.request.urlopen(_request("/api/chat", body), timeout=600) as answer:
        for line in filter(None, (raw.strip() for raw in answer)):
            piece = json.loads(line)
            if "error" in piece:
                raise RuntimeError(piece["error"])
            if (piece.get("message") or {}).get("content"):
                first = first or time.perf_counter() - started
                pieces += 1
            if piece.get("done"):
                tokens = int(piece.get("eval_count") or pieces)
    return {"seconds": time.perf_counter() - started, "first": first, "tokens": tokens}


def measure(clients: int) -> float:
    """Tokens per second of `clients` asking at the same moment."""
    started = time.perf_counter()
    with ThreadPoolExecutor(clients) as pool:
        answers = list(pool.map(ask, range(1, clients + 1)))
    wall = time.perf_counter() - started
    speed = sum(a["tokens"] for a in answers) / wall
    print(
        f"{clients:>8} {wall:>8.1f} {speed:>10.1f} {min(a['first'] for a in answers):>12.1f} {max(a['first'] for a in answers):>12.1f}", flush=True,
    )
    return speed


def main() -> int:
    load_dotenv_file()
    if not os.environ.get("CABBAGE_API_KEY"):
        print("[FAIL] No CABBAGE_API_KEY in the environment or .env")
        return 1
    counts = sorted({int(a) for a in sys.argv[1:]} | {1}) if sys.argv[1:] else [1, 2, 3, 4, 5]
    try:
        with urllib.request.urlopen(_request("/api/tags"), timeout=15) as answer:
            print("[OK] Models:", ", ".join(m["name"] for m in json.load(answer).get("models", [])))
        ask(0)  # loads the model; not measured
        print(f"{'clients':>8} {'wall s':>8} {'tokens/s':>10} {'first token':>12} {'last client':>12}")
        speeds = {n: measure(n) for n in counts}
    except urllib.error.HTTPError as exc:
        print(f"[FAIL] HTTP {exc.code}: {exc.read().decode('utf-8', errors='replace')[:500]}")
        return 1
    except (OSError, RuntimeError) as exc:
        print(f"[FAIL] {exc}")
        return 1
    best = 1
    for n in counts[1:]:
        if speeds[n] >= WORTH_IT * speeds[best]:
            best = n
    if best == 1:
        print("[WARN] More clients are not faster together: the proxy answers one request after another. Set 1.")
    else:
        print(f"[OK] {best} at once: {speeds[best] / speeds[1]:.1f}x the speed of one.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
