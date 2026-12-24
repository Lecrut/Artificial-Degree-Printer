"""Does the proxy's model take a window larger than 32k, and does it keep the start of a long prompt?

Same proxy and model as proxy_test.py. Reads the model's trained context length from /api/show, then for every
num_ctx sends one prompt filling ~80% of it, with a password at the very start and the question at the end: Ollama
cuts an overlong prompt from its start (where the harness puts the instructions), so a wrong answer means truncation.
`prompt_eval_count` says how many tokens the model actually read.

Usage: python scripts/probe_context.py [num_ctx ...]   (default: 32768 65536; key CABBAGE_API_KEY from .env, as the harness)
"""
from __future__ import annotations

import json
import os
import sys
import time
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from adk.core.connection import load_dotenv_file  # noqa: E402

PROXY_BASE = "https://pkapust.iis.p.lodz.pl/ollama_piat"
MODEL = "qwen4:35b"
SECRET = "KALAFIOR-7351"


def _post(path: str, body: dict, timeout: int) -> dict:
    req = urllib.request.Request(
        f"{PROXY_BASE}{path}", data=json.dumps(body).encode("utf-8"), method="POST",
        headers={"Authorization": f"Bearer {os.environ['CABBAGE_API_KEY'].strip()}", "Content-Type": "application/json"},
    )
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode("utf-8"))


def trained_context() -> None:
    info = _post("/api/show", {"model": MODEL}, 30)
    lengths = {k: v for k, v in (info.get("model_info") or {}).items() if k.endswith("context_length")}
    print(f"{MODEL}: trained context {lengths or '?'}; parameters: {info.get('parameters', '').strip() or '-'}")


def probe(num_ctx: int) -> None:
    target_tokens = int(num_ctx * 0.8)
    line = "Record {i}: the sensor at station {i} reported a nominal reading and no anomaly was logged.\n"
    filler, i = [], 0
    while len("".join(filler)) / 3.5 < target_tokens:
        filler.append(line.format(i=i))
        i += 1
    prompt = (f"Remember this password: {SECRET}. You will be asked for it at the end.\n\n" + "".join(filler)
              + "\nWhat was the password given at the very beginning? Answer with the password only.")
    t0 = time.perf_counter()
    try:
        out = _post("/api/chat", {
            "model": MODEL, "stream": False, "think": False,
            "messages": [{"role": "user", "content": prompt}],
            "options": {"num_ctx": num_ctx, "num_predict": 32},
        }, 900)
    except Exception as exc:  # report and go on with the next size
        print(f"num_ctx={num_ctx}: FAILED after {time.perf_counter() - t0:.0f}s: {exc}")
        return
    answer = ((out.get("message") or {}).get("content") or "").strip()
    print(f"num_ctx={num_ctx}: sent ~{target_tokens} tokens, model read prompt_eval_count={out.get('prompt_eval_count')}, "
          f"{time.perf_counter() - t0:.0f}s, answer={answer[:40]!r} -> {'START KEPT' if SECRET in answer else 'START LOST'}")


if __name__ == "__main__":
    load_dotenv_file()
    trained_context()
    for n in [int(a) for a in sys.argv[1:]] or [32768, 65536]:
        probe(n)
