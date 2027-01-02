"""Holds every research parameter, factor levels, smoke overrides and display labels for the benchmark analysis experiment, with no data-loading logic."""

DATASET_LEVELS: list[str] = ['benchmarks', 'ablation']
STATUS_LEVELS: list[str] = ['COMPLETED', 'COMPLETED_WITH_GAPS', 'COMPLETED_WITH_FAILURES', 'FAILED']
COMPLETED_STATUSES: list[str] = ['COMPLETED']
GAPPED_STATUSES: list[str] = ['COMPLETED_WITH_GAPS', 'COMPLETED_WITH_FAILURES']
FAILED_STATUSES: list[str] = ['FAILED']
ABLATION_MAX_TASKS: int = 50
SMOKE_OVERRIDES: dict[str, int] = {'ABLATION_MAX_TASKS': 5}
LABELS: dict[str, str] = {
    'median_replan_count': 'Mediana liczby przeplanowań',
    'median_total_tokens': 'Mediana zużycia tokenów',
    'median_elapsed_seconds': 'Mediana czasu wykonania [s]',
    'median_repair_cycles': 'Mediana cykli naprawczych',
    'completion_rate': 'Wskaźnik ukończenia',
    'benchmarks': 'Pełny benchmark',
    'ablation': 'Ablacja',
    'COMPLETED': 'Zadania zakończone pomyślnie',
    'COMPLETED_WITH_GAPS': 'Zadania zakończone z lukami',
    'COMPLETED_WITH_FAILURES': 'Zadania zakończone z niepowodzeniami',
    'FAILED': 'Zadania nieudane',
    'completed': 'Zadania zakończone pomyślnie',
    'gapped': 'Zadania zakończone z lukami',
    'failed': 'Zadania nieudane',
    'with_h': 'Z hipergrafem',
    'with_evo': 'Z ewolucją',
    'without_hypergraph': 'Bez hipergrafu',
    'baseline': 'Wariant bazowy',
}
