import concurrent.futures
import json
import time
import urllib.error
import urllib.request

PROXY_BASE = "https://pkapust.iis.p.lodz.pl/ollama_piat"  # Update to your proxy URL
API_KEY = ""                               # in env
MODEL = "qwen3.8:27b"
NUM_CLIENTS = 2                                 # Change to 3 to test 3 concurrent clients


def check_proxy() -> None:
    req = urllib.request.Request(
        f"{PROXY_BASE}/api/tags",
        headers={"Authorization": f"Bearer {API_KEY}", "Accept": "application/json"},
    )
    with urllib.request.urlopen(req, timeout=15) as resp:
        data = json.loads(resp.read().decode("utf-8"))
        models = [m.get("name") for m in data.get("models", [])]
        print(f"[OK] Proxy auth works (HTTP {resp.status}). Models: {models}\n")


def run_client(client_id: int) -> dict:
    payload = json.dumps({
        "model": MODEL,
        "stream": True,
        "think": True,
        "messages": [
            {
                "role": "user",
                "content": (
                    f"Client {client_id}: Write a 120-word explanation of how GPU "
                    "memory bandwidth affects LLM token generation speed."
                ),
            }
        ],
    }).encode("utf-8")

    req = urllib.request.Request(
        f"{PROXY_BASE}/api/chat",
        data=payload,
        method="POST",
        headers={
            "Authorization": f"Bearer {API_KEY}",
            "Content-Type": "application/json",
            "Accept": "application/x-ndjson",
        },
    )

    t0 = time.perf_counter()
    ttft = None
    chunks = 0
    reply_parts = []
    thinking_parts = []

    with urllib.request.urlopen(req, timeout=300) as resp:
        for raw in resp:
            line = raw.decode("utf-8", errors="replace").strip()
            if not line:
                continue
            msg = json.loads(line)
            if "error" in msg:
                raise RuntimeError(msg["error"])

            message = msg.get("message") or {}
            content = message.get("content") or ""
            thinking = message.get("thinking") or ""

            if thinking:
                thinking_parts.append(thinking)
            if content:
                if ttft is None:
                    ttft = time.perf_counter() - t0
                    print(f"[Client {client_id}] first token in {ttft:.2f}s")
                reply_parts.append(content)
                chunks += 1
            if msg.get("done"):
                break

    elapsed = time.perf_counter() - t0
    tps = chunks / max(elapsed - (ttft or 0.0), 0.001)
    print(f"[Client {client_id}] done in {elapsed:.2f}s | ~{chunks} tokens (~{tps:.1f} tok/s)")
    return {
        "id": client_id,
        "elapsed": elapsed,
        "chunks": chunks,
        "reply": "".join(reply_parts),
        "thinking": "".join(thinking_parts),
    }


if __name__ == "__main__":
    try:
        check_proxy()
        wall_start = time.perf_counter()
        with concurrent.futures.ThreadPoolExecutor(max_workers=NUM_CLIENTS) as pool:
            futures = [pool.submit(run_client, i + 1) for i in range(NUM_CLIENTS)]
            results = [f.result() for f in futures]
        wall_total = time.perf_counter() - wall_start
    except urllib.error.HTTPError as e:
        print(f"[FAIL] HTTP {e.code}: {e.read().decode('utf-8', errors='replace')}")
        raise SystemExit(1)

    sum_durations = sum(r["elapsed"] for r in results)
    print(f"\nWall time: {wall_total:.2f}s | Sum of client times: {sum_durations:.2f}s")
    if wall_total < sum_durations * 0.75:
        print("[OK] Confirmed parallel execution across clients.")
    else:
        print("[WARN] Requests ran sequentially — check PHP-FPM/Apache worker count or upstream queueing.")

    for r in sorted(results, key=lambda x: x["id"]):
        print(f"\n{'=' * 20} Client {r['id']} Response {'=' * 20}")
        if r["thinking"]:
            print(f"[Thinking]\n{r['thinking']}\n")
        print(r["reply"])