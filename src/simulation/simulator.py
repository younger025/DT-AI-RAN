from src.data_models import Scenario, SimulationResult
from src.propagation.ray_tracer import trace_paths_for_all_ues
from src.ai.traditional_optimizer import TraditionalBeamOptimizer
from src.ai.dt_ran_optimizer import DTRanBeamOptimizer
from src.simulation.kpi_summary import summarize_global_kpis, compare_results
from src.config import (
    DEFAULT_FREQUENCY_GHZ,
    DEFAULT_TX_POWER_DBM,
    DEFAULT_BANDWIDTH_MHZ,
    DEFAULT_NOISE_DBM,
    DEFAULT_INTERFERENCE_TRADITIONAL_DB,
    DEFAULT_INTERFERENCE_DT_RAN_DB,
)


def build_simulation_config(
    frequency_ghz: float,
    tx_power_dbm: float,
    bandwidth_mhz: float,
    noise_dbm: float,
    mode: str,
) -> dict:
    interference_db = DEFAULT_INTERFERENCE_TRADITIONAL_DB
    if mode == "dt_ran":
        interference_db = DEFAULT_INTERFERENCE_DT_RAN_DB

    return {
        "frequency_ghz": frequency_ghz,
        "tx_power_dbm": tx_power_dbm,
        "bandwidth_mhz": bandwidth_mhz,
        "noise_dbm": noise_dbm,
        "interference_db": interference_db,
    }


def run_simulation(
    scenario: Scenario,
    mode: str,
    config: dict,
) -> SimulationResult:
    paths_by_ue = trace_paths_for_all_ues(scenario, config)

    if mode == "traditional":
        optimizer = TraditionalBeamOptimizer()
    else:
        optimizer = DTRanBeamOptimizer()

    decisions_by_ue = {}
    for ue in scenario.ues:
        paths = paths_by_ue.get(ue.id, [])
        decision = optimizer.select_best_path(ue, paths, scenario, {})
        decisions_by_ue[ue.id] = decision

    global_kpis = summarize_global_kpis(paths_by_ue, decisions_by_ue)

    return SimulationResult(
        mode=mode,
        scenario=scenario,
        paths_by_ue=paths_by_ue,
        decisions_by_ue=decisions_by_ue,
        global_kpis=global_kpis,
    )


def run_compare_simulation(
    scenario: Scenario,
    config: dict,
) -> tuple[SimulationResult, SimulationResult, dict]:
    trad_config = build_simulation_config(
        config["frequency_ghz"],
        config["tx_power_dbm"],
        config["bandwidth_mhz"],
        config["noise_dbm"],
        "traditional",
    )
    dt_config = build_simulation_config(
        config["frequency_ghz"],
        config["tx_power_dbm"],
        config["bandwidth_mhz"],
        config["noise_dbm"],
        "dt_ran",
    )

    traditional_result = run_simulation(scenario, "traditional", trad_config)
    dt_result = run_simulation(scenario, "dt_ran", dt_config)
    comparison = compare_results(traditional_result, dt_result)

    return traditional_result, dt_result, comparison
