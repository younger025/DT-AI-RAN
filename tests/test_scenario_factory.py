from src.scenario.scenario_factory import create_scenario, list_available_scenarios
from src.data_models import Scenario


class TestListAvailableScenarios:
    def test_returns_list(self):
        scenarios = list_available_scenarios()
        assert len(scenarios) >= 3
        for s in scenarios:
            assert "id" in s
            assert "name" in s
            assert "description" in s


class TestCreateScenario:
    def test_shanghai_cbd(self):
        scenario = create_scenario("shanghai_cbd_demo", 28.0, 30.0, seed=42)
        assert isinstance(scenario, Scenario)
        assert len(scenario.buildings) > 0
        assert scenario.base_station is not None
        assert len(scenario.ues) == 5

    def test_shenzhen_canyon(self):
        scenario = create_scenario("shenzhen_canyon_demo", 28.0, 30.0, seed=88)
        assert isinstance(scenario, Scenario)
        assert len(scenario.buildings) > 0
        assert scenario.base_station is not None

    def test_beijing_dense(self):
        scenario = create_scenario("beijing_dense_demo", 28.0, 30.0, seed=123)
        assert isinstance(scenario, Scenario)
        assert len(scenario.buildings) > 0
        assert scenario.base_station is not None

    def test_bs_on_average_building(self):
        scenario = create_scenario("shanghai_cbd_demo", 28.0, 30.0, seed=42)
        bs = scenario.base_station
        heights = sorted([b.height for b in scenario.buildings])
        n = len(heights)
        avg_height = sum(heights) / n
        assert abs(bs.position.z - avg_height) < sum(heights) / n * 0.8

    def test_bs_not_on_tallest(self):
        scenario = create_scenario("shanghai_cbd_demo", 28.0, 30.0, seed=42)
        bs = scenario.base_station
        tallest = max(scenario.buildings, key=lambda b: b.height)
        assert bs.position.z < tallest.height - 10

    def test_ues_have_types(self):
        scenario = create_scenario("shanghai_cbd_demo", 28.0, 30.0, seed=42)
        ue_types = {ue.ue_type for ue in scenario.ues}
        assert "vehicle" in ue_types
        assert "pedestrian" in ue_types
