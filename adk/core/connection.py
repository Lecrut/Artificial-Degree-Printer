"""Connection Manager for ADK LLM Providers (Google Gemini API & Local Ollama).

Implements single-point connection handling, endpoint health probes, and model selection.
Ensures offline safety: unit tests run via local Ollama or deterministic fallback without external network calls.
"""

from __future__ import annotations

import json
import os
import urllib.error
import urllib.request
import time
from pathlib import Path
from typing import Any


def load_dotenv_file(dotenv_path: str | Path | None = None) -> dict[str, str]:
    """Load key=value pairs from .env into os.environ without external dependencies."""
    candidates: list[Path] = []
    if dotenv_path:
        candidates.append(Path(dotenv_path))
    else:
        adk_root = Path(__file__).resolve().parent.parent
        repo_root = adk_root.parent
        candidates.extend([repo_root / ".env", adk_root / ".env"])

    loaded: dict[str, str] = {}
    for path in candidates:
        if not path.exists():
            continue
        for raw_line in path.read_text(encoding="utf-8").splitlines():
            line = raw_line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            key, _, val = line.partition("=")
            key = key.strip()
            val = val.strip().strip('"').strip("'")
            if key and key not in os.environ:
                os.environ[key] = val
            loaded[key] = val
    return loaded


CABBAGE_DEFAULT_URL = "https://pkapust.iis.p.lodz.pl/ollama_piat"
CABBAGE_DEFAULT_MODEL = "qwen3.8:27b"


def _cabbage_base() -> str:
    return os.environ.get("CABBAGE_URL", CABBAGE_DEFAULT_URL).rstrip("/")


def _cabbage_headers(*, stream: bool = False) -> dict[str, str]:
    accept = "application/x-ndjson, application/json" if stream else "application/json"
    headers = {"Content-Type": "application/json", "Accept": accept}
    key = os.environ.get("CABBAGE_API_KEY", "").strip()
    if key:
        headers["Authorization"] = f"Bearer {key}"
    return headers


class LLMConnectionManager:
    """Unified connector for Google Gemini API, local Ollama, and deterministic fallback."""

    def __init__(self, provider: str | None = None) -> None:
        load_dotenv_file()
        self.provider = (provider or os.environ.get("HARNESS_PROVIDER", "auto")).strip().lower()
        self.api_key = os.environ.get("GEMINI_API_KEY") or os.environ.get("GOOGLE_API_KEY", "")

    def _probe_ollama_tags(self, timeout: float = 2.0) -> tuple[bool, list[str], str | None]:
        """Quickly check if local Ollama server is reachable and list installed models."""
        ollama_generate_url = os.environ.get("OLLAMA_URL", "http://localhost:11434/api/generate")
        ollama_base = ollama_generate_url.split("/api/")[0].rstrip("/")
        ollama_tags_url = f"{ollama_base}/api/tags"
        try:
            req = urllib.request.Request(ollama_tags_url, method="GET")
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                data = json.loads(resp.read().decode("utf-8"))
                models = [str(m.get("name", "")) for m in data.get("models", []) if isinstance(m, dict) and m.get("name")]
                return True, models, None
        except Exception as exc:
            return False, [], str(exc)

    def resolve_provider(self) -> str:
        """Determine active provider ('google', 'ollama', 'cabbage' or 'mock'); `cabbage` only when asked for."""
        if self.provider in ("google", "ollama", "cabbage", "mock"):
            return self.provider

        if self.api_key:
            return "google"

        if os.environ.get("HARNESS_USE_OLLAMA") == "1":
            return "ollama"

        # Outside pytest unit tests, auto-detect running local Ollama server
        if "PYTEST_CURRENT_TEST" not in os.environ:
            reachable, _, _ = self._probe_ollama_tags(timeout=1.5)
            if reachable:
                return "ollama"

        return "mock"


    def resolve_model_name(self, provider: str, model_tier: str) -> str:
        """Return model identifier for the given provider and tier ('SML' or 'LRM')."""
        tier_upper = model_tier.upper()
        if provider == "google":
            if tier_upper == "LRM":
                return os.environ.get("HARNESS_GOOGLE_LRM_MODEL", "gemini-3.6-flash")
            return os.environ.get("HARNESS_GOOGLE_SML_MODEL", "gemini-2.5-flash")
        elif provider == "ollama":
            if tier_upper == "LRM":
                return os.environ.get(
                    "HARNESS_OLLAMA_LRM_MODEL",
                    "qwen3-coder:latest",
                )
            return os.environ.get(
                "HARNESS_OLLAMA_SML_MODEL",
                "gemma4:e2b",
            )
        elif provider == "cabbage":
            return os.environ.get(f"HARNESS_CABBAGE_{tier_upper}_MODEL", CABBAGE_DEFAULT_MODEL)
        else:
            return f"mock-{model_tier.lower()}"


    def get_google_model_pool(self, model_tier: str | None = None, primary_model: str | None = None) -> list[str]:
        """Return an ordered failover pool of Google models for the given tier (Series 3 for LRM, Series 2 for SML)."""
        tier = (model_tier or "LRM").upper()
        if tier == "LRM":
            env_val = os.environ.get("HARNESS_GOOGLE_LRM_MODELS") or os.environ.get("HARNESS_GOOGLE_LRM_MODEL")
            defaults = [
                "gemini-3.6-flash",
                "gemini-3-flash-preview",
                "gemini-3.5-flash",
                "gemini-3.7-flash",
                "gemini-3.1-flash-lite",
            ]
        else:
            env_val = os.environ.get("HARNESS_GOOGLE_SML_MODELS") or os.environ.get("HARNESS_GOOGLE_SML_MODEL")
            defaults = [
                "gemini-2.5-flash",
                "gemini-2.5-flash-lite",
                "gemini-flash-latest",
            ]

        pool: list[str] = []
        if env_val:
            for item in env_val.split(","):
                m = item.strip()
                if m and m not in pool:
                    pool.append(m)

        if primary_model and primary_model not in pool:
            pool.insert(0, primary_model)

        for d in defaults:
            if d not in pool:
                pool.append(d)

        return pool

    def call_google_gemini(
        self,
        model_name: str,
        combined_prompt: str,
        timeout: int = 180,
        system_prompt: str | None = None,
        user_prompt: str | None = None,
        model_tier: str | None = None,
    ) -> dict[str, Any]:
        """Call Google Gemini API with dynamic multi-model carousel failover across candidate models on 429/503/404."""
        if not self.api_key:
            raise RuntimeError("GEMINI_API_KEY environment variable is not set")

        candidates = self.get_google_model_pool(model_tier, primary_model=model_name)
        if model_name in candidates:
            candidates.remove(model_name)
            candidates.insert(0, model_name)

        user_content = user_prompt if user_prompt is not None else combined_prompt
        payload: dict[str, Any] = {
            "contents": [
                {
                    "role": "user",
                    "parts": [{"text": user_content}],
                }
            ],
            "generationConfig": {
                "temperature": 0.2,
                "responseMimeType": "application/json",
                "thinkingConfig": {
                    "thinkingBudget": int(os.environ.get("HARNESS_GOOGLE_THINKING_BUDGET", "0")),
                },
            },
        }
        if system_prompt:
            payload["systemInstruction"] = {
                "parts": [{"text": system_prompt}],
            }
        body_bytes = json.dumps(payload).encode("utf-8")

        last_exc: Exception | None = None
        for pass_idx in range(2):
            for model_candidate in candidates:
                clean_model = model_candidate if model_candidate.startswith("models/") else f"models/{model_candidate}"
                url = (
                    f"https://generativelanguage.googleapis.com/v1beta/{clean_model}:generateContent"
                    f"?key={self.api_key}"
                )
                req = urllib.request.Request(
                    url,
                    data=body_bytes,
                    headers={"Content-Type": "application/json"},
                    method="POST",
                )
                try:
                    with urllib.request.urlopen(req, timeout=timeout) as resp:
                        data = json.loads(resp.read().decode("utf-8"))
                        candidates_list = data.get("candidates", [])
                        text = ""
                        if candidates_list:
                            parts = candidates_list[0].get("content", {}).get("parts", [])
                            if parts:
                                text = parts[0].get("text", "")
                        usage = data.get("usageMetadata", {})
                        p_tok = int(usage.get("promptTokenCount") or 0)
                        c_tok = int(usage.get("candidatesTokenCount") or 0)
                        t_tok = int(usage.get("totalTokenCount") or (p_tok + c_tok))
                        return {
                            "status": "ok",
                            "model_used": model_candidate,
                            "raw_text": text,
                            "raw_payload": data,
                            "prompt_tokens": p_tok,
                            "completion_tokens": c_tok,
                            "total_tokens": t_tok,
                        }
                except urllib.error.HTTPError as err:
                    last_exc = err
                    if err.code in (429, 503, 404, 410):
                        print(
                            f"  [GEMINI CAROUSEL ROTACJA] Model '{clean_model}' zwrocil HTTP {err.code} ({err.reason}). "
                            f"Natychmiast przelaczam na nastepny model z puli...",
                            flush=True,
                        )
                        continue
                    raise
                except Exception as err:
                    last_exc = err
                    raise

            if pass_idx == 0:
                print("  [GEMINI CAROUSEL] Wyczerpano pierwsza runde puli modeli (wszystkie zwrocily 429/503). Czekam 5s przed kolejna runda...", flush=True)
                time.sleep(5.0)

        if last_exc:
            raise last_exc

    def call_ollama(
        self,
        model_name: str,
        combined_prompt: str,
        timeout: int = int(os.environ.get("HARNESS_LLM_WALL_CLOCK_LIMIT_S", "600")),
        system_prompt: str | None = None,
        user_prompt: str | None = None,
        model_tier: str | None = None,
    ) -> dict[str, Any]:
        """Call local Ollama /api/generate endpoint with failover on HTTP 500 context errors.

        `HARNESS_OLLAMA_<SML|LRM>_NUM_GPU` (optional) pins a tier's layers on GPU (`0` = CPU only). With 8 GB of
        VRAM the two models cannot share the GPU, so every switch reloaded one of them (12-21 s, 102 times in the
        2026-11-13 run); the large, rarely used model living in RAM keeps both resident (Audit IV §IV.8 W1)."""
        ollama_url = os.environ.get("OLLAMA_URL", "http://localhost:11434/api/generate")
        options: dict[str, Any] = {
            "num_ctx": int(os.environ.get("OLLAMA_NUM_CTX", "32768")),
            "num_predict": int(os.environ.get("OLLAMA_NUM_PREDICT", "8192")),
        }
        num_gpu = os.environ.get(f"HARNESS_OLLAMA_{(model_tier or '').upper()}_NUM_GPU") if model_tier else None
        if num_gpu not in (None, ""):
            options["num_gpu"] = int(num_gpu)
        body_dict: dict[str, Any] = {
            "model": model_name,
            "prompt": user_prompt if user_prompt is not None else combined_prompt,
            "stream": False,
            "format": "json",
            "think": False,
            "options": options,
        }
        # ~3.5 characters per token: a prompt over the window is cut silently from the start by Ollama.
        est_tokens = int((len(body_dict["prompt"]) + len(system_prompt or "")) / 3.5)
        if est_tokens + int(options["num_predict"]) > int(options["num_ctx"]):
            print(
                f"  [OLLAMA] Szacowany prompt ~{est_tokens} tokenów + {options['num_predict']} na odpowiedź przekracza "
                f"num_ctx={options['num_ctx']}; początek promptu zostanie ucięty.",
                flush=True,
            )
        if system_prompt:
            body_dict["system"] = system_prompt
        req_body = json.dumps(body_dict).encode("utf-8")
        req = urllib.request.Request(
            ollama_url,
            data=req_body,
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        try:
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                raw_resp = json.loads(resp.read().decode("utf-8"))
                p_tok = int(raw_resp.get("prompt_eval_count") or 0)
                c_tok = int(raw_resp.get("eval_count") or 0)
                t_tok = p_tok + c_tok
                done_reason = str(raw_resp.get("done_reason") or "")
                if done_reason == "length":
                    print(
                        f"  [OLLAMA] Odpowiedź modelu {model_name} ucięta po {c_tok} tokenach (num_predict); "
                        "JSON będzie niekompletny.",
                        flush=True,
                    )
                return {
                    "status": "ok",
                    "raw_text": raw_resp.get("response", "{}"),
                    "raw_payload": raw_resp,
                    "prompt_tokens": p_tok,
                    "completion_tokens": c_tok,
                    "total_tokens": t_tok,
                    "done_reason": done_reason,
                }
        except urllib.error.HTTPError as err:
            err_body = ""
            try:
                err_body = err.read().decode("utf-8", errors="ignore")
            except Exception:
                pass
            print(f"  [OLLAMA HTTP {err.code}] {err.reason}: {err_body}", flush=True)
            # Automatic recovery: retry using the model's native Modelfile context window if 500 error was raised
            if err.code == 500 and "options" in body_dict:
                print("  [OLLAMA RECOVERY] Próba ponowna z natywnym kontekstem modelu (bez restrictive options)...", flush=True)
                body_fallback = dict(body_dict)
                body_fallback.pop("options", None)
                req_fallback = urllib.request.Request(
                    ollama_url,
                    data=json.dumps(body_fallback).encode("utf-8"),
                    headers={"Content-Type": "application/json"},
                    method="POST",
                )
                try:
                    with urllib.request.urlopen(req_fallback, timeout=timeout) as resp:
                        raw_resp = json.loads(resp.read().decode("utf-8"))
                        p_tok = int(raw_resp.get("prompt_eval_count") or 0)
                        c_tok = int(raw_resp.get("eval_count") or 0)
                        return {
                            "status": "ok",
                            "raw_text": raw_resp.get("response", "{}"),
                            "raw_payload": raw_resp,
                            "prompt_tokens": p_tok,
                            "completion_tokens": c_tok,
                            "total_tokens": p_tok + c_tok,
                        }
                except Exception:
                    pass
            raise

    def _read_cabbage_stream(self, req: urllib.request.Request, timeout: int, model_name: str) -> dict[str, Any]:
        parts: list[str] = []
        last_msg: dict[str, Any] = {}
        p_tok, c_tok, chunks, done_reason = 0, 0, 0, ""
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            for raw_line in resp:
                line = raw_line.decode("utf-8", errors="replace").strip()
                if not line:
                    continue
                msg = json.loads(line)
                if msg.get("error"):
                    raise OSError(f"Cabbage proxy error: {msg['error']}")
                last_msg = msg
                content = (msg.get("message") or {}).get("content") or ""
                if content:
                    parts.append(content)
                    chunks += 1
                usage = msg.get("usage") if isinstance(msg.get("usage"), dict) else {}
                p_tok = int(msg.get("prompt_eval_count") or usage.get("prompt_tokens") or p_tok)
                c_tok = int(msg.get("eval_count") or usage.get("completion_tokens") or c_tok)
                done_reason = str(msg.get("done_reason") or done_reason)
                if msg.get("done"):
                    break
        c_tok = c_tok or chunks
        if done_reason == "length":
            print(f"  [CABBAGE] Odpowiedź modelu {model_name} ucięta po {c_tok} tokenach (num_predict); JSON będzie niekompletny.", flush=True)
        return {
            "status": "ok",
            "raw_text": "".join(parts) or "{}",
            "raw_payload": last_msg,
            "prompt_tokens": p_tok,
            "completion_tokens": c_tok,
            "total_tokens": p_tok + c_tok,
            "done_reason": done_reason,
        }

    def call_cabbage(
        self,
        model_name: str,
        combined_prompt: str,
        timeout: int = int(os.environ.get("HARNESS_LLM_WALL_CLOCK_LIMIT_S", "600")),
        system_prompt: str | None = None,
        user_prompt: str | None = None,
    ) -> dict[str, Any]:
        """The `cabbage` provider: an Ollama behind the university proxy (`CABBAGE_URL`, key `CABBAGE_API_KEY` as a
        Bearer token), streamed over `/api/chat` (`application/x-ndjson`) the way `proxy_test.py` checked so the Apache/PHP
        proxy never drops a long silent call. JSON only, no thinking (`CABBAGE_THINK=1` turns it on)."""
        if not os.environ.get("CABBAGE_API_KEY", "").strip():
            raise RuntimeError("CABBAGE_API_KEY environment variable is not set")
        user_text = user_prompt if user_prompt is not None else combined_prompt
        messages = [{"role": "system", "content": system_prompt}] if system_prompt else []
        messages.append({"role": "user", "content": user_text})
        options = {
            "num_ctx": int(os.environ.get("CABBAGE_NUM_CTX") or os.environ.get("OLLAMA_NUM_CTX", "32768")),
            "num_predict": int(os.environ.get("CABBAGE_NUM_PREDICT") or os.environ.get("OLLAMA_NUM_PREDICT", "8192")),
        }
        est_tokens = int((len(user_text) + len(system_prompt or "")) / 3.5)
        if est_tokens + options["num_predict"] > options["num_ctx"]:
            print(
                f"  [CABBAGE] Szacowany prompt ~{est_tokens} tokenów + {options['num_predict']} na odpowiedź przekracza "
                f"num_ctx={options['num_ctx']}; początek promptu zostanie ucięty.",
                flush=True,
            )
        body: dict[str, Any] = {
            "model": model_name, "messages": messages, "stream": True, "format": "json",
            "think": os.environ.get("CABBAGE_THINK") == "1", "options": options,
        }
        url, headers = f"{_cabbage_base()}/api/chat", _cabbage_headers(stream=True)
        req = urllib.request.Request(url, data=json.dumps(body).encode("utf-8"), headers=headers, method="POST")
        try:
            return self._read_cabbage_stream(req, timeout, model_name)
        except urllib.error.HTTPError as err:
            err_body = ""
            try:
                err_body = err.read().decode("utf-8", errors="ignore")[:500]
            except Exception:
                pass
            print(f"  [CABBAGE HTTP {err.code}] {err.reason}: {err_body}", flush=True)
            if err.code in (401, 403):
                raise RuntimeError(f"Cabbage proxy rejected CABBAGE_API_KEY (HTTP {err.code}): {err_body}") from err
            if err.code == 500 and "options" in body:
                print("  [CABBAGE RECOVERY] Próba ponowna z natywnym kontekstem modelu (bez restrictive options)...", flush=True)
                fallback = {k: v for k, v in body.items() if k != "options"}
                req_fb = urllib.request.Request(url, data=json.dumps(fallback).encode("utf-8"), headers=headers, method="POST")
                try:
                    return self._read_cabbage_stream(req_fb, timeout, model_name)
                except Exception:
                    pass
            raise

    def _probe_cabbage_tags(self, timeout: float = 5.0) -> tuple[bool, list[str], str | None]:
        """Whether the proxy answers with this key, and the models it serves."""
        try:
            req = urllib.request.Request(f"{_cabbage_base()}/api/tags", headers=_cabbage_headers(), method="GET")
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                data = json.loads(resp.read().decode("utf-8"))
                return True, [str(m.get("name")) for m in data.get("models", []) if isinstance(m, dict) and m.get("name")], None
        except Exception as exc:
            return False, [], str(exc)

    def check_llm_access(self) -> dict[str, Any]:
        """Verify availability of Google Gemini API, local Ollama server, and Mock fallback without running benchmarks."""
        dotenv_vars = load_dotenv_file()
        resolved = self.resolve_provider()
        sml_model = self.resolve_model_name(resolved, "SML")
        lrm_model = self.resolve_model_name(resolved, "LRM")

        has_gemini_key = bool(self.api_key)
        ollama_generate_url = os.environ.get("OLLAMA_URL", "http://localhost:11434/api/generate")
        ollama_reachable, ollama_models, ollama_error = self._probe_ollama_tags(timeout=3.0)
        cabbage = self._probe_cabbage_tags() if self.provider == "cabbage" else (False, [], "not probed (--provider cabbage)")

        return {
            "configured_provider": self.provider,
            "resolved_provider": resolved,
            "sml_model": sml_model,
            "lrm_model": lrm_model,
            "dotenv_loaded": bool(dotenv_vars),
            "google_api_key_present": has_gemini_key,
            "ollama": {
                "url": ollama_generate_url,
                "reachable": ollama_reachable,
                "installed_models": ollama_models,
                "error": ollama_error,
            },
            "cabbage": {
                "url": _cabbage_base(),
                "api_key_present": bool(os.environ.get("CABBAGE_API_KEY")),
                "reachable": cabbage[0],
                "installed_models": cabbage[1],
                "error": cabbage[2],
            },
            "mock": {
                "available": True,
                "description": "Deterministic internal mock with AST templates and instant response.",
            },
        }

