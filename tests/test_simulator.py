from src.data_models import SimulationResult
from src.scenario.scenario_factory import create_scenario, list_available_scenarios
from src.simulation.simulator import (
    build_simulation_config,
    run_simulation,
    run_compare_simulation,
)


class TestBuildSimulationConfig:
    def test_traditional_mode(self):
        cfg = build_simulation_config(28.0, 30.0, 100.0, -94.0, "traditional")
        assert cfg["frequency_ghz"] == 28.0
        assert cfg["tx_power_dbm"] == 30.0
        assert cfg["bandwidth_mhz"] == 100.0

    def test_dt_ran_mode(self):
        cfg = build_simulation_config(28.0, 30.0, 100.0, -94.0, "dt_ran")
        assert cfg["frequency_ghz"] == 28.0


class TestRunSimulation:
    def test_traditional_returns_result(self):
        scenario = create_scenario("shanghai_cbd_demo", 28.0, 30.0, seed=42)
        cfg = build_simulation_config(28.0, 30.0, 100.0, -94.0, "traditional")
        result = run_simulation(scenario, "traditional", cfg)
        assert isinstance(result, SimulationResult)
        assert result.mode == "traditional"

    def test_dt_ran_returns_result(self):
        scenario = create_scenario("shanghai_cbd_demo", 28.0, 30.0, seed=42)
        cfg = build_simulation_config(28.0, 30.0, 100.0, -94.0, "dt_ran")
        result = run_simulation(scenario, "dt_ran", cfg)
        assert isinstance(result, SimulationResult)
        assert result.mode == "dt_ran"

    def test_paths_by_ue_count(self):
        scenario = create_scenario("shanghai_cbd_demo", 28.0, 30.0, seed=42)
        cfg = build_simulation_config(28.0, 30.0, 100.0, -94.0, "traditional")
        result = run_simulation(scenario, "traditional", cfg)
        assert len(result.paths_by_ue) == len(scenario.ues)

    def test_decisions_by_ue_count(self):
        scenario = create_scenario("shanghai_cbd_demo", 28.0, 30.0, seed=42)
        cfg = build_simulation_config(28.0, 30.0, 100.0, -94.0, "dt_ran")
        result = run_simulation(scenario, "dt_ran", cfg)
        assert len(result.decisions_by_ue) == len(scenario.ues)

    def test_global_kpis_contain_keys(self):
        scenario = create_scenario("shanghai_cbd_demo", 28.0, 30.0, seed=42)
        cfg = build_simulation_config(28.0, 30.0, 100.0, -94.0, "dt_ran")
        result = run_simulation(scenario, "dt_ran", cfg)
        assert "avg_sinr_db" in result.global_kpis
        assert "avg_throughput_mbps" in result.global_kpis
        assert "avg_path_loss_db" in result.global_kpis
        assert "outage_probability" in result.global_kpis


class TestRunCompareSimulation:
    def test_returns_three_results(self):
        scenario = create_scenario("shanghai_cbd_demo", 28.0, 30.0, seed=42)
        cfg = build_simulation_config(28.0, 30.0, 100.0, -94.0, "compare")
        trad, dt, comp = run_compare_simulation(scenario, cfg)
        assert isinstance(trad, SimulationResult)
        assert isinstance(dt, SimulationResult)
        assert isinstance(comp, dict)

    def test_comparison_has_keys(self):
        scenario = create_scenario("shanghai_cbd_demo", 28.0, 30.0, seed=42)
        cfg = build_simulation_config(28.0, 30.0, 100.0, -94.0, "compare")
        _, _, comp = run_compare_simulation(scenario, cfg)
        assert "sinr_gain_db" in comp
        assert "throughput_gain_ratio" in comp
        assert "path_loss_reduction_db" in comp
        assert "outage_reduction" in comp
