from __future__ import annotations

import argparse
import faulthandler
import json
import os
from pathlib import Path
from typing import Any

from adk.benchmarks.ablation import ABLATIONS
from adk.benchmarks.experiment import EXPERIMENTS_DIR, experiment_spec
from adk.benchmarks.llm_logging import export_task_llm_interactions
from adk.benchmarks.runner import run_benchmark_suite
from adk.benchmarks.inputs import TICTACTOE_BENCHMARK_PROMPT
from adk.benchmarks.tasks import AUTHOR_THESIS_EXAMPLE, BENCHMARK_TASKS
from adk.core.connection import LLMConnectionManager
from adk.core.console import survive_lost_console
from adk.core.llm_trace import get_llm_telemetry, reset_llm_telemetry
from adk.core.logger import get_process_logger
from adk.core.models import reset_runtime_state
from adk.orchestrator import NeuroSymbolicOrchestrator
from adk.tools.building.template_manager import (
    detect_template_from_prompt,
    parse_template_flag,
    prompt_user_for_template,
)

DEFAULT_BENCHMARK_TASK = TICTACTOE_BENCHMARK_PROMPT

# Per-run state that must start clean for every scenario so evolution history, failure ledger,
# HITL gate status, validation report and the task queue do not leak across scenarios.
# The project hypergraph and the blueprint belong to one run's plan: they are removed, and the plan builds them anew.
# So are the outline the redesign revises and the two audits of the previous scenario's code and thesis.
_PLAN_STATE_FILES = ("hypergraph.json", "academic_blueprint.json", "plan_outline.json", "implementation_audit.json", "factual_audit.json")


def _reset_volatile_state(adk_root: str | Path | None) -> None:
    """Reset per-run state files to their canonical empty form before a fresh scenario run."""
    base = Path(adk_root) if adk_root else Path(__file__).resolve().parent / "adk"
    state_dir = base / "state"
    reset_runtime_state(state_dir)
    for fname in _PLAN_STATE_FILES:
        (state_dir / fname).unlink(missing_ok=True)


SCENARIO_DEFINITIONS: dict[str, dict[str, Any]] = {
    "1": {
        "name": "SCENARIUSZ 1: Warstwy 1-3 (Bez samoewolucji W4 i bez dokumentacji/docków)",
        "enable_layer4": False,
        "include_docs": False,
    },
    "l1-l3-nodocs": {
        "name": "SCENARIUSZ 1: Warstwy 1-3 (Bez samoewolucji W4 i bez dokumentacji/docków)",
        "enable_layer4": False,
        "include_docs": False,
    },
    "2": {
        "name": "SCENARIUSZ 2: Warstwy 1-4 z Samoewolucją (Bez dokumentacji/docków)",
        "enable_layer4": True,
        "include_docs": False,
    },
    "l1-l4-nodocs": {
        "name": "SCENARIUSZ 2: Warstwy 1-4 z Samoewolucją (Bez dokumentacji/docków)",
        "enable_layer4": True,
        "include_docs": False,
    },
    "3": {
        "name": "SCENARIUSZ 3: Pełny System (Warstwy 1-4 + Samoewolucja + Dokumentacja \\ref_ast / \\ref_csv)",
        "enable_layer4": True,
        "include_docs": True,
    },
    "full": {
        "name": "SCENARIUSZ 3: Pełny System (Warstwy 1-4 + Samoewolucja + Dokumentacja \\ref_ast / \\ref_csv)",
        "enable_layer4": True,
        "include_docs": True,
    },
}


def _simulated(provider: str) -> bool:
    """The `mock` provider means simulated agents answer: this entry point is the one place that wires them in."""
    return LLMConnectionManager(provider=provider).resolve_provider() == "mock"


def run_scenario(
    scenario_key: str,
    provider: str = "auto",
    task_prompt: str = DEFAULT_BENCHMARK_TASK,
    adk_root: str | Path | None = None,
    interactive_gates: bool = False,
    multi_cycle_waves: bool = False,
    template_override: str | None = None,
) -> dict[str, Any]:
    """Run one of the 3 neuro-symbolic harness scenarios and return structured results."""
    if scenario_key not in SCENARIO_DEFINITIONS:
        raise ValueError(
            f"Nieznany scenariusz '{scenario_key}'. Dostępne: 1, 2, 3, l1-l3-nodocs, l1-l4-nodocs, full."
        )

    cfg = SCENARIO_DEFINITIONS[scenario_key]
    logger = get_process_logger()
    logger.log_step("MAIN_SCENARIO", f"=== URUCHAMIANIE: {cfg['name']} (provider={provider}, multi_cycle_waves={multi_cycle_waves}) ===")

    tpl_name, t_type = parse_template_flag(template_override)
    if tpl_name == "ask":
        tpl_name, t_type = prompt_user_for_template(context_label=cfg["name"])
    elif tpl_name is None and cfg["include_docs"]:
        det = detect_template_from_prompt(task_prompt)
        if not det.get("is_certain", False):
            tpl_name, t_type = prompt_user_for_template(
                context_label=cfg["name"],
                default_template=str(det.get("template_name") or "thesis_plodz"),
                default_thesis_type=str(det.get("thesis_type") or "inzynierska"),
            )

    reset_llm_telemetry()
    _reset_volatile_state(adk_root)
    if _simulated(provider):
        from adk.mocks import install_simulated_agents

        install_simulated_agents()
    orch = NeuroSymbolicOrchestrator(
        adk_root=adk_root,
        enable_layer4=cfg["enable_layer4"],
        include_docs=cfg["include_docs"],
        provider=provider,
        interactive_gates=interactive_gates,
    )
    result = orch.run(
        user_prompt=task_prompt,
        interactive_gates=interactive_gates,
        multi_cycle_waves=multi_cycle_waves,
        template_name=tpl_name,
        thesis_type=t_type,
    )
    result["scenario_name"] = cfg["name"]

    telemetry = get_llm_telemetry()
    interactions = telemetry.get("interactions", [])
    if interactions:
        log_dir = Path(adk_root) / "logs" if adk_root else Path(__file__).resolve().parent / "adk" / "logs"
        conn = LLMConnectionManager(provider=provider)
        resolved_prov = conn.resolve_provider()
        export_task_llm_interactions(
            output_dir=log_dir,
            interactions=interactions,
            task_id=f"scenario_{scenario_key}",
            title_pl=cfg["name"],
            domain="Neuro-Symbolic Scenario",
            provider=resolved_prov,
            lrm_model=conn.resolve_model_name(resolved_prov, "LRM"),
            sml_model=conn.resolve_model_name(resolved_prov, "SML"),
        )
        result["llm_interactions_md"] = str(log_dir / "llm_interactions.md")
        result["llm_interactions_jsonl"] = str(log_dir / "llm_interactions.jsonl")

    return result



def main() -> None:
    faulthandler.enable()  # a crash of a C library leaves its stack on the console (26.12: a run died without a word)
    survive_lost_console()  # a viewer reload must not kill the run at its next print
    parser = argparse.ArgumentParser(
        description="Neuro-Symbolic Harness (ADK) - Launcher 3 scenariuszy testowych"
    )
    parser.add_argument(
        "--scenario",
        "-s",
        default="3",
        choices=["1", "2", "3", "l1-l3-nodocs", "l1-l4-nodocs", "full", "all"],
        help=(
            "Wybór scenariusza: "
            "1 (l1-l3-nodocs) = Warstwy 1-3 bez samoewolucji i bez docków; "
            "2 (l1-l4-nodocs) = Warstwy 1-4 z samoewolucją bez docków; "
            "3 (full) = Pełny system (W1-W4 + docki); "
            "all = Uruchom wszystkie 3 po kolei."
        ),
    )
    parser.add_argument(
        "--provider",
        "-p",
        default="auto",
        choices=["auto", "google", "ollama", "cabbage", "mock"],
        help="Dostawca modelu LLM: google (GEMINI_API_KEY z .env), ollama, cabbage (Ollama przez proxy uczelni, CABBAGE_API_KEY z .env), auto lub mock.",
    )
    parser.add_argument(
        "--task",
        "-t",
        default=DEFAULT_BENCHMARK_TASK,
        help="Zadanie wejściowe dla systemu (domyślnie: Kółko i Krzyżyk z Q-Learningiem w Pythonie).",
    )
    parser.add_argument(
        "--single-cycle",
        action="store_true",
        help="Ogranicz do pojedynczej pętli naprawczej (domyślnie: pełne wieloetapowe fale napraw i ewolucji multi-cycle waves).",
    )
    parser.add_argument(
        "--interactive-gates",
        action="store_true",
        help="Włącz interaktywne potwierdzanie bramek promotorskich HITL (GATE_1, GATE_2, GATE_3) w konsoli.",
    )
    parser.add_argument(
        "--check-llm",
        action="store_true",
        help="Sprawdź wyłącznie dostępność i konfigurację LLM (Google API / lokalna Ollama / Mock) bez uruchamiania zadań.",
    )
    parser.add_argument(
        "--benchmark-suite",
        action="store_true",
        help="Uruchom pełny pakiet 4 zadań benchmarkowych (RL, ML Anomaly, Graph A*, Federated Learning) z samoewolucją ADK oraz generowaniem kodu, LaTeX, HTML i PDF.",
    )
    parser.add_argument(
        "--benchmark-task",
        default=None,
        help="Uruchom wybrane zadanie z pakietu benchmarkowego (np. '1'/'rl', '2'/'ml', '3'/'graph', '4'/'fed').",
    )
    parser.add_argument(
        "--resume-from",
        default=None,
        help="Wznów jedno zadanie (--benchmark-task) albo eksperyment (--experiment) ze stanu wcześniejszego przebiegu: folder piaskownicy "
        "(_evolved_adk_state/<zadanie>) albo folder wyników (benchmarks/<zadanie>). Zweryfikowane pliki nie są powtarzane.",
    )
    parser.add_argument(
        "--author-feedback",
        default=None,
        help="Z --resume-from: folder z poprawionym przez autora LaTeX-em (import.tex/.zip, exported.tex) i uwagami "
        "(notes.json); harness porównuje, ocenia i dokłada pracę na starcie wznowienia (viewer: „Wznów z poprawkami”).",
    )
    parser.add_argument(
        "--experiment",
        default=None,
        help="Uruchom eksperyment z adk/workspace/experiments/<nazwa>/experiment.json (temat wklejony w viewerze); "
        "z --ask-human agent może dopytać autora, a bramki promotora czekają na odpowiedź w viewerze.",
    )
    parser.add_argument(
        "--ask-human",
        action="store_true",
        help="Człowiek w pętli (benchmark albo eksperyment): agent może dopytać przed planem, a bramki promotora "
        "czekają na odpowiedź w viewerze (Na żywo).",
    )
    parser.add_argument(
        "--parallel",
        type=int,
        choices=range(1, 6),
        default=None,
        help="Ile zapytań do modelu naraz (1-5, domyślnie 1 albo HARNESS_PARALLEL): zadania, których nic nie blokuje, piszą się równolegle.",
    )
    parser.add_argument(
        "--ablation",
        choices=list(ABLATIONS),
        default=None,
        help="Badanie ablacyjne (z --benchmark-task): none = bez decyzji hipergrafu i bez samoewolucji, h = sam hipergraf, "
        "evo = sama samoewolucja, h-evo = oba. Wynik w benchmarks/<zadanie>__<wariant>_r<n>, n = następny wolny numer.",
    )
    parser.add_argument(
        "--list-examples",
        action="store_true",
        help="Wypisz tematy zadań benchmarkowych jako JSON (przykłady w formularzu eksperymentu w viewerze).",
    )
    parser.add_argument(
        "--template",
        "-T",
        default=None,
        help=(
            "Szablon dokumentu LaTeX: "
            "'plodz' / 'inzynierska' (Praca Inżynierska PŁ), "
            "'magisterska' (Praca Magisterska PŁ), "
            "'ieee' / 'paper' (Artykuł Naukowy IEEEtran), "
            "lub 'ask' (zapytaj interaktywnie w konsoli)."
        ),
    )
    parser.add_argument(
        "--verbose-llm",
        "-v",
        action="store_true",
        help="Wypisuj pełne prompty i odpowiedzi LLM na żywo w terminalu podczas wykonywania zadań.",
    )
    args = parser.parse_args()

    if args.ablation and (args.experiment or args.resume_from or args.ask_human or not (args.benchmark_suite or args.benchmark_task)):
        parser.error("--ablation działa tylko z --benchmark-task / --benchmark-suite, bez --resume-from i --ask-human")
    if args.parallel is not None:
        os.environ["HARNESS_PARALLEL"] = str(args.parallel)
    if args.verbose_llm:
        os.environ["HARNESS_VERBOSE_PROMPTS"] = "1"
        os.environ["HARNESS_VERBOSE_CONSOLE"] = "1"

    if args.check_llm:
        conn = LLMConnectionManager(provider=args.provider)
        status_info = conn.check_llm_access()
        print("=" * 80)
        print("DIAGNOSTYKA DOSTĘPU DO LLM (ADK Connection Manager)")
        print("=" * 80)
        print(f"Skonfigurowany provider : {status_info['configured_provider']}")
        print(f"Aktywny (resolved)      : {status_info['resolved_provider']}")
        print(f"Model SML (szybki)      : {status_info['sml_model']}")
        print(f"Model LRM (reasoning)   : {status_info['lrm_model']}")
        print(f"Plik .env wczytany      : {status_info['dotenv_loaded']}")
        print(f"Klucz GEMINI_API_KEY    : {'OBECNY' if status_info['google_api_key_present'] else 'BRAK'}")
        print(f"Lokalna Ollama URL      : {status_info['ollama']['url']}")
        print(f"Ollama dostępna         : {'TAK' if status_info['ollama']['reachable'] else 'NIE'}")
        if status_info["ollama"]["installed_models"]:
            print(f"Modele w Ollama         : {', '.join(status_info['ollama']['installed_models'])}")
        elif status_info["ollama"]["error"]:
            print(f"Info połączenia Ollama  : {status_info['ollama']['error']}")
        cabbage = status_info["cabbage"]
        print(f"Cabbage (proxy) URL     : {cabbage['url']}")
        print(f"Klucz CABBAGE_API_KEY   : {'OBECNY' if cabbage['api_key_present'] else 'BRAK'}")
        print(f"Cabbage dostępny        : {'TAK' if cabbage['reachable'] else 'NIE'}" + (f" ({', '.join(cabbage['installed_models'])})" if cabbage["installed_models"] else f" — {cabbage['error']}"))
        print("=" * 80)
        return

    if args.list_examples:
        examples = [
            {"task_id": t.task_id, "title": t.title_pl, "topic": t.prompt, "document": t.thesis_type}
            for t in BENCHMARK_TASKS.values()
        ]
        print(json.dumps([AUTHOR_THESIS_EXAMPLE, *examples], ensure_ascii=False))
        return

    if args.experiment:
        simulate = None
        if _simulated(args.provider):
            from adk.mocks import install_simulated_agents as simulate
        suite_res = run_benchmark_suite(
            provider=args.provider,
            output_root=EXPERIMENTS_DIR,
            simulate_agents=simulate,
            specs=[experiment_spec(args.experiment)],
            ask_human=args.ask_human,
            resume_from=args.resume_from,
            author_feedback=args.author_feedback,
        )
        print(f"ZAKOŃCZONO EKSPERYMENT {args.experiment}: {suite_res['tasks'][0].get('orchestrator_status')}")
        print(f"Wyniki: {EXPERIMENTS_DIR / args.experiment}")
        return

    if args.benchmark_suite or args.benchmark_task:
        selected = [k.strip() for k in args.benchmark_task.split(',') if k.strip()] if args.benchmark_task else None
        simulate = None
        if _simulated(args.provider):
            from adk.mocks import install_simulated_agents as simulate
        suite_res = run_benchmark_suite(
            task_keys=selected,
            provider=args.provider,
            template_override=args.template,
            simulate_agents=simulate,
            resume_from=args.resume_from,
            ask_human=args.ask_human,
            author_feedback=args.author_feedback,
            ablation=args.ablation,
        )
        print("=" * 80)
        print(
            f"ZAKOŃCZONO PAKIET BENCHMARKÓW ADK (provider={suite_res['provider']}, "
            f"LRM={suite_res.get('lrm_model')}, SML={suite_res.get('sml_model')})"
        )
        print(
            f"Całkowity czas: {suite_res['total_elapsed_ms']:.1f} ms ({suite_res['total_elapsed_seconds']:.2f} s) | "
            f"Odpytania LLM: {suite_res.get('total_llm_calls', 0)} (w tym sieciowe do LLM: {suite_res.get('total_live_network_calls', 0)})"
        )
        print(f"Zbiorczy raport PDF: {suite_res['master_summary_pdf']}")
        print("Stan ewolucji W4   : zapisany autonomicznie w każdym folderze zadania (.\\benchmarks\\<zadanie>\\evolved_adk\\)")
        print("=" * 80)
        print("LOKALIZACJA WYNIKÓW (KAŻDE ZADANIE W OSOBNYM PODKATALOGU, NIC SIĘ NIE NADPISUJE):")
        print("  * Główny folder w repozytorium : .\\benchmarks\\")
        print("  * Wyewoluowany ADK per zadanie : .\\benchmarks\\<zadanie>\\evolved_adk\\")
        print("=" * 80)
        for t_res in suite_res["tasks"]:
            art = t_res["artifacts"]
            evo = t_res["evolution"]
            llm_t = t_res.get("llm_telemetry", {})
            slug = t_res["task_id"]
            print(f"[{t_res['task_id']}] {t_res['title_pl']}")
            print(f"  * Dedykowany podkatalog: benchmarks\\{slug}\\")
            print(
                f"  * Czas zadania : {t_res['timings_ms']['total_task_ms'] / 1000.0:.2f} s "
                f"(LLM Inference: {t_res['timings_ms'].get('llm_inference_ms', 0.0) / 1000.0:.2f} s "
                f"[{llm_t.get('live_network_calls', 0)}/{llm_t.get('calls_count', 0)} zapytań], "
                f"Kod+PDF: {t_res['timings_ms']['code_and_pdf_publish_ms'] / 1000.0:.2f} s)"
            )
            print(
                f"  * Cykle W1-W4  : {t_res.get('replan_count', 0)} pełne pętle naprawczo-ewolucyjne (W2->W3->W4->W1->W2->W3) | "
                f"Status: {t_res.get('orchestrator_status')}"
            )
            print(f"  * Ewolucja W4  : {evo['new_events_in_task']} | Aktywni agenci ({len(evo['active_agents'])}): {evo['active_agents']}")
            if "llm_interactions_md" in art:
                print(f"  * Prompty/odpowiedzi: {art['llm_interactions_md']}")
                print(f"  * Ślad JSONL   : {art.get('llm_interactions_jsonl', '')}")
            decisions = t_res.get("decisions", [])
            if decisions:
                print(f"  * Podjęte decyzje LLM ({len(decisions)}):")
                for d_idx, d_text in enumerate(decisions[:4], start=1):
                    print(f"      {d_idx}. {d_text}")
                if len(decisions) > 4:
                    print(f"      ... [oraz {len(decisions) - 4} kolejnych decyzji w llm_interactions.md]")
            if art.get("publish_error"):
                print(f"  * PUBLIKACJA NIEUDANA: {art['publish_error']}")
                continue
            print(f"  * Uruchom kod  : .\\.venv\\Scripts\\python.exe {art['runner_script']} --open-pdf")
            print(f"  * Podgląd PDF  : {art['pdf_path']}")
            print(f"  * LaTeX / HTML : {art['tex_path']}  |  {art['html_path']}")
        print("=" * 80)
        return

    scenarios_to_run = ["1", "2", "3"] if args.scenario == "all" else [args.scenario]

    for sc in scenarios_to_run:
        res = run_scenario(
            scenario_key=sc,
            provider=args.provider,
            task_prompt=args.task,
            interactive_gates=args.interactive_gates,
            multi_cycle_waves=not args.single_cycle,
            template_override=args.template,
        )
        print("=" * 80)
        print(f"ZAKONCZONO:   {res['scenario_name']}")
        print(f"Status:       {res['status']}")
        print(f"Zadania:      {len(res.get('tasks', []))} ({[t['task_id'] + ':' + t['status'] for t in res.get('tasks', [])]})")
        print(f"Petle napraw: {res.get('replan_count', 0)}")
        if "llm_interactions_md" in res:
            print(f"Prompty LLM:  {res['llm_interactions_md']}")
            print(f"Slad JSONL:   {res['llm_interactions_jsonl']}")
        elif "log_files" in res:
            print(f"Pelny log:    {res['log_files']['process_log']}")
            print(f"Slad JSONL:   {res['log_files']['agent_trace_jsonl']}")
        print("=" * 80)



if __name__ == "__main__":
    main()
