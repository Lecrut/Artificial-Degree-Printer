"""What a simulated team of agents knows about one benchmark: the answers a good agent would give (fixtures) and
the mistakes a real small model makes on the first try (`flaws`). The harness never sees this module; the agents in
`adk/mocks/agents.py` answer from it."""

from __future__ import annotations

from dataclasses import dataclass, field

from adk.mocks import code_fixtures as fx
from adk.mocks import recorded_anomaly, recorded_own_project, recorded_pathfinding, recorded_tictactoe

# Mistakes the simulated agents make once, then correct after the harness's feedback (see agents.py):
FLAWS = (
    "planner_unrunnable_plan",  # the first outline has an extra module the experiment never uses
    "critic_blocks_once",  # the main plan critic raises a blocking finding on the outline once
    "module_misses_promise",  # the first interface of the entrypoint's module lacks the entrypoint it was to provide
    "module_critic_blocks_once",  # the critic of the first module designed raises a blocking finding
    "coder_breaks_signature",  # the first answer for the entrypoint module renames its function (spec gate)
    "coder_adds_helper",  # the plotting module comes with a helper file it imports (recorded in H)
    "tester_uses_undeclared_name",  # the first test imports a name the interface does not declare
    "writer_bad_pointer",  # the first chapter cites a symbol that does not exist (verification, fast repair)
    "coder_leaves_stub",  # the first answer for the entrypoint module keeps the stub bodies (NOT_IMPLEMENTED)
    "outline_promises_with_keywords",  # the first outline writes its promises as `class X: <Class>` / `def f()` (02, 2026-11-22)
    "second_module_critic_blocks",  # the critic of a second module blocks too: two places, so the planner is evolved
    "plot_run_fails",  # the first figures script raises when the harness runs it after the experiment (DATA_FAILED, 01)
    "writer_bare_math_in_section",  # a later section of a chapter has `\times` outside math (02 of 4.12, §LVI P3/P4)
    "outline_promises_nested_member",  # the outline promises `train_and_evaluate.result` (01 of 13.12: `Env.action_space.n`)
    "writer_flat_edit",  # the repair's edit is not wrapped in `edits` (02 of 13.12: 12 answers refused for it)
    "writer_mechanical_slips",  # a pointer under a wrong file, `\\gamma`, a bare `\alpha` (12-13.12): the harness repairs them
)
ENTRYPOINT = "core.py:train_and_evaluate"


def config_source(nodes: list[tuple[str, str]]) -> str:
    return "\n\n".join(code for _symbol, code in nodes) + "\n"


def interfaces(nodes: list[tuple[str, str]], core_code: str, **extra: str) -> dict[str, str]:
    """The plan's interfaces of a simulated project: the fixture sources (the harness keeps only their stubs)."""
    return {"config.py": config_source(nodes), "core.py": core_code, **extra}


@dataclass(frozen=True)
class MockScenario:
    name: str
    config_ast_nodes: list[tuple[str, str]]
    core_code: str
    test_code: str
    plot_script: str = ""
    thesis_statement: str = ""
    metrics: list[str] = field(default_factory=list)
    thesis_chapters: list[tuple[str, str]] = field(default_factory=list)
    missing_specialization: str | None = None
    flaws: frozenset[str] = frozenset()
    recorded: str | None = None  # the module of `adk/mocks/` whose recorded project the agents answer from

    def interfaces(self) -> dict[str, str]:
        extra = {"plot_results.py": self.plot_script} if self.plot_script else {}
        return interfaces(self.config_ast_nodes, self.core_code, **extra)


# A benchmark scenario makes every mistake that can occur in one run (the two entrypoint mistakes exclude each other).
_ALL_FLAWS = frozenset(FLAWS) - {"coder_leaves_stub"}

SCENARIOS: dict[str, MockScenario] = {
    # Unit tests and the scenario runner: well-behaved agents on the Tic-Tac-Toe fixtures.
    "default": MockScenario(
        name="default",
        config_ast_nodes=fx.TICTACTOE_CONFIG_AST_NODES,
        core_code=fx.TICTACTOE_CORE_CODE,
        test_code=fx.TICTACTOE_TEST_CODE,
        plot_script=fx.TICTACTOE_PLOT_SCRIPT,  # every plan declares its figures (§XIII.8)
        thesis_statement="Deterministic neuro-symbolic verification eliminates metric hallucinations.",
        metrics=["win_rate", "draw_rate"],
        thesis_chapters=[(fx.TICTACTOE_DOC_SECTION_TITLE, fx.TICTACTOE_DOC_SECTION_CONTENT)],
    ),
    "01_rl_tictactoe": MockScenario(
        name="01_rl_tictactoe",
        config_ast_nodes=fx.TICTACTOE_CONFIG_AST_NODES,
        core_code=fx.TICTACTOE_CORE_CODE,
        test_code=fx.TICTACTOE_TEST_CODE,
        plot_script=fx.TICTACTOE_PLOT_SCRIPT,
        thesis_statement=(
            "This thesis presents a pure-Python reinforcement learning agent applying tabular Q-learning to "
            "Tic-Tac-Toe, evaluated against a uniform random baseline under reproducible neuro-symbolic verification."
        ),
        metrics=["win_rate", "draw_rate", "loss_rate"],
        thesis_chapters=fx.TICTACTOE_THESIS_CHAPTERS,
        flaws=_ALL_FLAWS,
    ),
    "02_ml_anomaly_detection": MockScenario(
        name="02_ml_anomaly_detection",
        config_ast_nodes=fx.ANOMALY_CONFIG_AST_NODES,
        core_code=fx.ANOMALY_CORE_CODE,
        test_code=fx.ANOMALY_TEST_CODE,
        plot_script=fx.ANOMALY_PLOT_SCRIPT,
        thesis_statement=(
            "This thesis proposes a robust multi-channel anomaly detector combining median absolute deviation "
            "scaling with a random subspace ensemble, demonstrating superior precision and recall over univariate Z-score."
        ),
        metrics=["precision", "recall", "f1_score", "false_alarm_rate"],
        thesis_chapters=fx.ANOMALY_THESIS_CHAPTERS,
        missing_specialization="anomaly_ml_specialist",
        flaws=_ALL_FLAWS,
    ),
    "03_graph_pathfinding": MockScenario(
        name="03_graph_pathfinding",
        config_ast_nodes=fx.PATHFINDING_CONFIG_AST_NODES,
        core_code=fx.PATHFINDING_CORE_CODE,
        test_code=fx.PATHFINDING_TEST_CODE,
        plot_script=fx.PATHFINDING_PLOT_SCRIPT,
        thesis_statement=(
            "This thesis evaluates Weighted Octile A* pathfinding on 8-connected obstacle grids against uninformed "
            "Dijkstra search, demonstrating over 5x reduction in vertex expansions while preserving path optimality."
        ),
        metrics=["success_rate", "path_optimality", "avg_expanded_nodes", "speedup_factor"],
        thesis_chapters=fx.PATHFINDING_THESIS_CHAPTERS,
        missing_specialization="graph_optimization_specialist",
        # The project and the mistakes of the live run of 29.11 (and of 27.-28.11), not the fixtures above.
        flaws=frozenset(recorded_pathfinding.RECORDED_FLAWS),
        recorded="recorded_pathfinding",
    ),
    # The project and the redesign of 02 of 29.11 (a key of its own: the fixture scenario above has its own story test).
    "recorded:02_ml_anomaly_detection": MockScenario(
        name="recorded:02_ml_anomaly_detection",
        config_ast_nodes=fx.ANOMALY_CONFIG_AST_NODES,
        core_code=fx.ANOMALY_CORE_CODE,
        test_code=fx.ANOMALY_TEST_CODE,
        missing_specialization="anomaly_ml_specialist",
        flaws=frozenset(recorded_anomaly.RECORDED_FLAWS),
        recorded="recorded_anomaly",
    ),
    "recorded:01_rl_tictactoe": MockScenario(
        name="recorded:01_rl_tictactoe",
        config_ast_nodes=fx.TICTACTOE_CONFIG_AST_NODES,
        core_code=fx.TICTACTOE_CORE_CODE,
        test_code=fx.TICTACTOE_TEST_CODE,
        flaws=frozenset(recorded_tictactoe.RECORDED_FLAWS),
        recorded="recorded_tictactoe",
    ),
    # A project the author uploaded (22.12): the project of 01 planned next to old files that share its names.
    "recorded:own_project": MockScenario(
        name="recorded:own_project",
        config_ast_nodes=fx.TICTACTOE_CONFIG_AST_NODES,
        core_code=fx.TICTACTOE_CORE_CODE,
        test_code=fx.TICTACTOE_TEST_CODE,
        flaws=frozenset(recorded_own_project.RECORDED_FLAWS),
        recorded="recorded_own_project",
    ),
    "04_federated_learning": MockScenario(
        name="04_federated_learning",
        config_ast_nodes=fx.FEDERATED_CONFIG_AST_NODES,
        core_code=fx.FEDERATED_CORE_CODE,
        test_code=fx.FEDERATED_TEST_CODE,
        plot_script=fx.FEDERATED_PLOT_SCRIPT,
        thesis_statement=(
            "This thesis evaluates the convergence stability and straggler resilience of Adaptive FedProx "
            "under Dirichlet non-IID data heterogeneity compared to standard FedAvg across 25 communication rounds."
        ),
        metrics=["final_accuracy", "straggler_resilience_rate"],
        thesis_chapters=fx.FEDERATED_THESIS_CHAPTERS,
        missing_specialization="federated_ml_specialist",
        flaws=_ALL_FLAWS,
    ),
}
